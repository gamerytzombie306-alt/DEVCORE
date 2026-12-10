"""SIGMA CORE command line interface.

Usage examples:
    sigma audit
    sigma models probe --provider ollama
    sigma run "Build a small CLI todo app" --executor mock
    sigma run "Explain SQLite WAL mode" --executor model --model qwen2.5:0.5b
    sigma skills audit ../.opencode/skills
    sigma memory search "routing decision"
    sigma verify report
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .agents import AgentWorkforce, Orchestrator
from .audit import audit_environment, render_audit
from .config import ConfigError, SigmaConfig, load_config, render_example_config
from .memory import MemoryLayer, MemoryStore
from .models.health import HealthMonitor, QuotaTracker
from .models.registry import ModelRegistry
from .models.router import ModelRouter, TaskProfile, profile_for_objective
from .providers import (
    ChatMessage,
    CompletionRequest,
    MockProvider,
    OpenAICompatibleProvider,
    ProviderError,
    ProviderPool,
)
from .security.secrets import redact
from .selfeval import ExperimentStore
from .skills import (
    CONFIRM_QUARANTINE,
    SkillError,
    SkillRegistry,
    SkillRejected,
    audit_skill,
    load_all,
    render_audit,
)
from .tasks import TaskOutcome, TaskStatus, TaskStore
from .util import write_json
from .verification import (
    BenchmarkRun,
    BenchmarkSuite,
    CapabilityStatus,
    StatusRegistry,
    compare_runs,
    environment_fingerprint,
)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def _config(args: argparse.Namespace) -> SigmaConfig:
    return load_config(getattr(args, "config", None))


def _print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False, default=str))


def _parse_json_arg(value: str | None, name: str) -> dict:
    if not value:
        return {}
    try:
        data = json.loads(value)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"--{name} must be valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise SystemExit(f"--{name} must be a JSON object")
    return data


def _build_pool(config: SigmaConfig) -> ProviderPool:
    pool = ProviderPool()
    for provider_id, provider in config.providers.items():
        if provider.kind == "mock":
            pool.add(MockProvider(provider_id))
        else:
            api_key = os.environ.get(provider.api_key_env) if provider.api_key_env else None
            pool.add(
                OpenAICompatibleProvider(
                    provider_id,
                    provider.base_url,
                    api_key=api_key,
                    timeout_s=provider.timeout_s,
                    max_retries=provider.max_retries,
                )
            )
    return pool


def _extract_json(text: str) -> dict:
    """Return the first JSON object embedded in model text, else {}."""
    start = text.find("{")
    while start != -1:
        depth = 0
        for index in range(start, len(text)):
            char = text[index]
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    try:
                        data = json.loads(text[start : index + 1])
                        if isinstance(data, dict):
                            return data
                    except json.JSONDecodeError:
                        pass
                    break
        start = text.find("{", start + 1)
    return {}


def _make_runner(
    config: SigmaConfig,
    registry: ModelRegistry,
    health: HealthMonitor,
    quota: QuotaTracker,
    pool: ProviderPool,
    workforce: AgentWorkforce,
    *,
    executor: str,
    model_override: str | None,
):
    def mock_runner(task, role):
        return TaskOutcome.success(
            summary=f"[mock] {role.name} handled: {task.title[:120]}",
            acceptance_met=list(role.acceptance),
            verdict="pass" if role.id in {"reviewer", "security"} else "done",
            executor="mock",
            warning="mock executor: no model was called",
        )

    def model_runner(task, role):
        model_id = model_override or task.assigned_model or config.default_model
        if not model_id:
            return TaskOutcome.failure("no model selected; pass --model or set routing.default_model", retryable=False)
        record = registry.get(model_id)
        provider_id = record.provider if record else "ollama"
        prompt = workforce.prompt_for(role.id, task.description or task.title)
        messages = [ChatMessage(role=item["role"], content=item["content"]) for item in prompt]
        messages.append(
            ChatMessage(
                role="user",
                content=(
                    "Acceptance criteria:\n"
                    + "\n".join(f"- {item}" for item in role.acceptance)
                    + '\n\nReply with a JSON object: {"verdict": "pass|fail|blocked", '
                    '"summary": "...", "acceptance_met": ["..."]}'
                ),
            )
        )
        try:
            response = pool.complete(
                provider_id,
                CompletionRequest(model=model_id, messages=messages, max_tokens=1024, temperature=0.2),
            )
        except ProviderError as exc:
            health.record_failure(model_id, str(exc))
            return TaskOutcome.failure(redact(str(exc)), retryable=exc.retryable)
        health.record_success(model_id, response.latency_ms)
        quota.record(provider_id, response.total_tokens)
        parsed = _extract_json(response.text)
        return TaskOutcome.success(
            summary=str(parsed.get("summary") or response.text[:1200]),
            verdict=parsed.get("verdict"),
            acceptance_met=parsed.get("acceptance_met") or [],
            raw_text=response.text[:4000],
            executor="model",
            model=model_id,
            latency_ms=response.latency_ms,
            usage=response.usage,
        )

    if executor == "mock":
        return mock_runner
    if executor == "model":
        return model_runner
    raise SystemExit(f"unknown executor {executor!r} (use mock or model)")


def _orchestrator(args: argparse.Namespace, config: SigmaConfig):
    db = config.db_path("sigma")
    registry = ModelRegistry(db)
    health = HealthMonitor(db)
    quota = QuotaTracker(db)
    router = ModelRouter(
        registry,
        health=health,
        quota=quota,
        daily_token_budget=config.daily_token_budget,
        allow_unverified=args.allow_unverified,
    )
    pool = _build_pool(config)
    workforce = AgentWorkforce()
    runner = _make_runner(
        config, registry, health, quota, pool, workforce,
        executor=args.executor, model_override=args.model,
    )
    store = TaskStore(config.db_path("tasks"))
    orchestrator = Orchestrator(
        store,
        router,
        runner,
        workforce=workforce,
        max_workers=config.max_workers,
        backoff_base=0.2,
    )
    return orchestrator, store, registry, health, quota, pool


def _cleanup(*objects: Any) -> None:
    for obj in objects:
        close = getattr(obj, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass


# ---------------------------------------------------------------------------
# commands: core
# ---------------------------------------------------------------------------
def cmd_init(args: argparse.Namespace) -> int:
    config = _config(args)
    for sub in ("data", "reports", "audits", "skills", "logs"):
        (config.home / sub).mkdir(parents=True, exist_ok=True)
    target = Path(args.output).expanduser() if args.output else config.workspace / "sigma.toml"
    if target.exists() and not args.force:
        print(f"config already exists: {target} (use --force to overwrite)")
        return 0
    target.write_text(render_example_config(), encoding="utf-8")
    print(f"initialised SIGMA home at {config.home}")
    print(f"wrote example config: {target}")
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    config = _config(args)
    audit = audit_environment(config, network=args.network)
    if args.save:
        target = config.home / "audits" / f"audit-{audit['generated_at'].replace(':', '').replace('-', '')}.json"
        write_json(target, audit)
        print(f"saved audit: {target}")
    if args.json:
        _print_json(audit)
    else:
        print(render_audit(audit))
    return 0


def cmd_config_show(args: argparse.Namespace) -> int:
    config = _config(args)
    _print_json(config.to_public_dict())
    return 0


# ---------------------------------------------------------------------------
# commands: models
# ---------------------------------------------------------------------------
def cmd_models_seed(args: argparse.Namespace) -> int:
    config = _config(args)
    registry = ModelRegistry(config.db_path("sigma"))
    try:
        count = registry.seed_file(args.file)
    finally:
        registry.close()
    print(f"seeded {count} model record(s) from {args.file}")
    return 0


def cmd_models_list(args: argparse.Namespace) -> int:
    config = _config(args)
    registry = ModelRegistry(config.db_path("sigma"))
    try:
        records = registry.list(
            provider=args.provider,
            status=args.status,
            local=True if args.local else None,
            supports_tools=True if args.tools else None,
        )
    finally:
        registry.close()
    if args.json:
        _print_json([record.to_dict() for record in records])
        return 0
    if not records:
        print("no models registered (sigma models seed --file config/models.example.json)")
        return 0
    for record in records:
        flags = []
        if record.supports_tools:
            flags.append("tools")
        if record.supports_vision:
            flags.append("vision")
        if record.local:
            flags.append("local")
        print(
            f"{record.id:<32} provider={record.provider:<10} status={record.status:<10} "
            f"ctx={record.context_window:<7} {' '.join(flags)}"
        )
    return 0


def cmd_models_show(args: argparse.Namespace) -> int:
    config = _config(args)
    registry = ModelRegistry(config.db_path("sigma"))
    try:
        record = registry.get(args.model)
        checks = registry.checks(args.model, limit=5) if record else []
    finally:
        registry.close()
    if record is None:
        print(f"unknown model: {args.model}", file=sys.stderr)
        return 1
    data = record.to_dict()
    data["recent_checks"] = checks
    _print_json(data)
    return 0


def cmd_models_route(args: argparse.Namespace) -> int:
    config = _config(args)
    db = config.db_path("sigma")
    registry = ModelRegistry(db)
    health = HealthMonitor(db)
    quota = QuotaTracker(db)
    try:
        router = ModelRouter(
            registry, health=health, quota=quota,
            daily_token_budget=config.daily_token_budget,
            allow_unverified=args.allow_unverified,
        )
        profile = profile_for_objective(args.objective)
        if args.complexity:
            profile = TaskProfile(
                complexity=args.complexity,
                needs_tools=args.tools or profile.needs_tools,
                needs_vision=args.vision or profile.needs_vision,
                estimated_input_tokens=profile.estimated_input_tokens,
                expected_output_tokens=profile.expected_output_tokens,
                latency_priority=profile.latency_priority,
                cost_priority=profile.cost_priority,
            )
        explanation = router.explain(profile)
    finally:
        _cleanup(registry, health, quota)
    if args.json:
        _print_json(explanation)
    else:
        print(f"objective: {args.objective}")
        print(f"complexity: {profile.complexity}, tools={profile.needs_tools}, vision={profile.needs_vision}")
        print(f"selected: {explanation['selected'] or 'none'}")
        if explanation["fallbacks"]:
            print(f"fallbacks: {', '.join(explanation['fallbacks'])}")
        for item in explanation["eligible"]:
            print(f"  {item['model']:<30} score={item['score']:.3f}  {'; '.join(item['reasons'])}")
        for item in explanation["rejected"]:
            print(f"  rejected {item['model']}: {'; '.join(item['reasons'])}")
    return 0 if explanation["selected"] else 1


def cmd_models_probe(args: argparse.Namespace) -> int:
    config = _config(args)
    provider = config.provider(args.provider)
    if provider is None:
        print(f"unknown provider: {args.provider}", file=sys.stderr)
        return 1
    if provider.kind != "openai_compatible":
        print(f"provider {provider.id} is not an HTTP provider", file=sys.stderr)
        return 1
    api_key = os.environ.get(provider.api_key_env) if provider.api_key_env else None
    client = OpenAICompatibleProvider(provider.id, provider.base_url, api_key=api_key, timeout_s=10)
    registry = ModelRegistry(config.db_path("sigma"))
    try:
        names = client.list_models()
        known = {record.id for record in registry.list(provider=provider.id)}
        for model_id in names:
            record = registry.get(model_id)
            if record is not None:
                registry.record_check(model_id, ok=True)
        for model_id in sorted(known - set(names)):
            registry.record_check(model_id, ok=False, error="not listed by provider")
    except ProviderError as exc:
        print(f"probe failed: {redact(str(exc))}", file=sys.stderr)
        return 1
    finally:
        registry.close()
    print(f"{provider.id} at {provider.base_url} lists {len(names)} model(s):")
    for name in names:
        print(f"  {name}")
    print("registered models were checked; update their status explicitly with the registry seed file if needed")
    return 0


# ---------------------------------------------------------------------------
# commands: tasks and orchestration
# ---------------------------------------------------------------------------
def cmd_task_create(args: argparse.Namespace) -> int:
    config = _config(args)
    store = TaskStore(config.db_path("tasks"))
    try:
        task = store.create_task(
            args.title, description=args.description, role=args.role,
            parent_id=args.parent, max_attempts=args.max_attempts,
        )
    finally:
        store.close()
    _print_json(task.to_dict())
    return 0


def cmd_task_list(args: argparse.Namespace) -> int:
    config = _config(args)
    store = TaskStore(config.db_path("tasks"))
    try:
        status = TaskStatus(args.status) if args.status else None
        tasks = store.list(status=status, parent_id=args.parent, limit=args.limit)
        stats = store.stats()
    finally:
        store.close()
    if args.json:
        _print_json({"tasks": [task.to_dict() for task in tasks], "stats": stats})
        return 0
    for task in tasks:
        print(f"{task.id}  {task.status:<9} {task.role:<14} {task.title[:70]}")
    print(f"\n{stats}")
    return 0


def cmd_task_show(args: argparse.Namespace) -> int:
    config = _config(args)
    store = TaskStore(config.db_path("tasks"))
    try:
        task = store.get(args.task)
        events = store.events(args.task, limit=args.events) if task else []
        deps = store.dependencies(args.task) if task else []
    finally:
        store.close()
    if task is None:
        print(f"unknown task: {args.task}", file=sys.stderr)
        return 1
    data = task.to_dict()
    data["dependencies"] = deps
    data["events"] = events
    _print_json(data)
    return 0


def cmd_task_stats(args: argparse.Namespace) -> int:
    config = _config(args)
    store = TaskStore(config.db_path("tasks"))
    try:
        stats = store.stats(parent_id=args.parent)
    finally:
        store.close()
    _print_json(stats)
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    config = _config(args)
    orchestrator, store, registry, health, quota, pool = _orchestrator(args, config)
    try:
        root, steps = orchestrator.plan(args.objective)
        children = store.children(root.id)
    finally:
        _cleanup(store, registry, health, quota, pool)
    if args.json:
        _print_json({"root": root.to_dict(), "tasks": [task.to_dict() for task in children]})
    else:
        print(f"root: {root.id}")
        for task in steps.values():
            print(f"  {task.id}  {task.role:<14} model={task.assigned_model or '-':<24} {task.title}")
        print(f"\nrun it with: sigma run --resume {root.id}")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    config = _config(args)
    orchestrator, store, registry, health, quota, pool = _orchestrator(args, config)
    try:
        if args.resume:
            report = orchestrator.run(root_id=args.resume)
        else:
            if not args.objective:
                print("provide an objective or --resume ROOT_ID", file=sys.stderr)
                return 2
            report = orchestrator.run(args.objective)
    finally:
        _cleanup(store, registry, health, quota, pool)
    data = report.to_dict()
    target = config.home / "reports" / f"{report.root_id}.json"
    write_json(target, data)
    if args.json:
        _print_json(data)
    else:
        print(f"objective: {report.objective}")
        print(f"root: {report.root_id}")
        print(f"verdict: {report.verdict}  (repair rounds: {report.repair_rounds})")
        print(f"models used: {report.models or 'runner-default'}")
        for issue in report.issues:
            print(f"  issue [{issue.kind}] {issue.role}: {issue.detail}")
        print(f"report: {target}")
    return 0 if report.verdict == "complete" else 1


# ---------------------------------------------------------------------------
# commands: skills
# ---------------------------------------------------------------------------
def cmd_skills_discover(args: argparse.Namespace) -> int:
    skills, failures = load_all(args.path)
    if args.json:
        _print_json({"skills": [skill.to_dict() for skill in skills], "failures": failures})
        return 0
    for skill in skills:
        print(f"{skill.name:<40} {skill.path}")
    for failure in failures:
        print(f"FAILED {failure['path']}: {failure['error']}", file=sys.stderr)
    print(f"\n{len(skills)} skill(s), {len(failures)} failure(s)")
    return 0


def cmd_skills_audit(args: argparse.Namespace) -> int:
    skills, failures = load_all(args.path)
    audits = []
    for skill in skills:
        try:
            audits.append(audit_skill(skill.path))  # type: ignore[arg-type]
        except SkillError as exc:
            failures.append({"path": str(skill.path), "error": str(exc)})
    if args.json:
        _print_json({"audits": [audit.to_dict() for audit in audits], "failures": failures})
        return 0
    for audit in audits:
        print(render_audit(audit))
        print()
    summary: dict[str, int] = {}
    for audit in audits:
        summary[audit.status] = summary.get(audit.status, 0) + 1
    print(f"summary: {summary}; failures: {len(failures)}")
    return 0


def cmd_skills_install(args: argparse.Namespace) -> int:
    config = _config(args)
    try:
        audit = audit_skill(args.path)
    except SkillError as exc:
        print(f"invalid skill: {exc}", file=sys.stderr)
        return 1
    registry = SkillRegistry(config.db_path("skills"))
    try:
        record = registry.install(
            audit, dest_dir=args.dest, force=args.force,
            confirm=args.confirm or "", source=args.source,
        )
    except SkillRejected as exc:
        print(str(exc), file=sys.stderr)
        return 1
    finally:
        registry.close()
    print(f"installed {record['name']} -> {record['path']} (status: {record['status']})")
    if audit.status != "approved":
        print(f"warning: audit status was {audit.status}: {audit.counts()}")
    return 0


def cmd_skills_list(args: argparse.Namespace) -> int:
    config = _config(args)
    registry = SkillRegistry(config.db_path("skills"))
    try:
        skills = registry.list(status=args.status)
    finally:
        registry.close()
    if args.json:
        _print_json(skills)
        return 0
    for skill in skills:
        print(f"{skill['name']:<40} {skill['status']:<12} {skill['path']}")
    if not skills:
        print("no skills installed")
    return 0


def cmd_skills_status(args: argparse.Namespace) -> int:
    config = _config(args)
    registry = SkillRegistry(config.db_path("skills"))
    try:
        record = registry.set_status(args.skill, args.status)
    except KeyError as exc:
        print(str(exc.args[0]) if exc.args else str(exc), file=sys.stderr)
        return 1
    finally:
        registry.close()
    print(f"{record['name']}: {record['status']}")
    return 0


# ---------------------------------------------------------------------------
# commands: memory
# ---------------------------------------------------------------------------
def cmd_memory_put(args: argparse.Namespace) -> int:
    config = _config(args)
    store = MemoryStore(config.db_path("memory"))
    try:
        memory = store.put(
            args.layer, args.key, args.content,
            tags=args.tags.split(",") if args.tags else (),
            scope=args.scope, confidence=args.confidence, source=args.source,
        )
    except ValueError as exc:
        store.close()
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    finally:
        try:
            store.close()
        except Exception:
            pass
    _print_json(memory.to_dict())
    return 0


def cmd_memory_get(args: argparse.Namespace) -> int:
    config = _config(args)
    store = MemoryStore(config.db_path("memory"))
    try:
        memory = store.get(args.layer, args.key)
    finally:
        store.close()
    if memory is None:
        print("not found", file=sys.stderr)
        return 1
    _print_json(memory.to_dict())
    return 0


def cmd_memory_search(args: argparse.Namespace) -> int:
    config = _config(args)
    store = MemoryStore(config.db_path("memory"))
    try:
        results = store.search(args.query, layer=args.layer, limit=args.limit)
    finally:
        store.close()
    if args.json:
        _print_json([memory.to_dict() for memory in results])
        return 0
    for memory in results:
        print(f"[{memory.layer}] {memory.key}: {memory.content[:120]}")
    if not results:
        print("no matches")
    return 0


def cmd_memory_list(args: argparse.Namespace) -> int:
    config = _config(args)
    store = MemoryStore(config.db_path("memory"))
    try:
        memories = store.list(layer=args.layer, scope=args.scope, limit=args.limit)
        stats = store.stats()
    finally:
        store.close()
    if args.json:
        _print_json({"memories": [memory.to_dict() for memory in memories], "stats": stats})
        return 0
    for memory in memories:
        print(f"[{memory.layer}] {memory.key} (v{memory.version}, {memory.scope}): {memory.content[:100]}")
    print(f"\n{stats}")
    return 0


def cmd_memory_export(args: argparse.Namespace) -> int:
    config = _config(args)
    store = MemoryStore(config.db_path("memory"))
    try:
        target = store.export_json(args.out)
    finally:
        store.close()
    print(f"exported to {target}")
    return 0


def cmd_memory_import(args: argparse.Namespace) -> int:
    config = _config(args)
    store = MemoryStore(config.db_path("memory"))
    try:
        result = store.import_json(args.file, overwrite=args.overwrite)
    finally:
        store.close()
    _print_json(result)
    return 0


def cmd_memory_forget(args: argparse.Namespace) -> int:
    config = _config(args)
    store = MemoryStore(config.db_path("memory"))
    try:
        removed = store.purge(args.layer, args.key) if args.purge else store.forget(args.layer, args.key)
    finally:
        store.close()
    print("removed" if removed else "not found")
    return 0 if removed else 1


# ---------------------------------------------------------------------------
# commands: verification and benchmarks
# ---------------------------------------------------------------------------
def cmd_verify_report(args: argparse.Namespace) -> int:
    config = _config(args)
    registry = StatusRegistry(config.db_path("verification"))
    try:
        report = registry.report()
        markdown = registry.render_markdown()
    finally:
        registry.close()
    if args.json:
        _print_json(report)
    elif args.markdown:
        print(markdown)
    else:
        print(f"capabilities: {report['total']}  {report['by_status']}")
        print(markdown)
    return 0


def cmd_verify_set(args: argparse.Namespace) -> int:
    config = _config(args)
    registry = StatusRegistry(config.db_path("verification"))
    try:
        if registry.get(args.capability) is None:
            registry.register(args.capability, args.name or args.capability)
        status = CapabilityStatus(args.status)
        capability = registry.set_status(
            args.capability, status, evidence_ids=args.evidence,
            blocked_reason=args.blocked_reason or "", notes=args.notes,
        )
    except (KeyError, ValueError) as exc:
        registry.close()
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    finally:
        try:
            registry.close()
        except Exception:
            pass
    _print_json(capability.to_dict())
    return 0


def cmd_bench_run(args: argparse.Namespace) -> int:
    config = _config(args)
    try:
        suite = BenchmarkSuite.load(args.suite)
    except (OSError, KeyError, ValueError) as exc:
        print(f"could not load suite: {exc}", file=sys.stderr)
        return 1
    if args.executor == "mock":
        executor = lambda case: f"mock[{case.id}]: {case.prompt}"  # noqa: E731
        model_label = "mock"
        provider_id = "mock"
    else:
        if not args.model:
            print("--model is required with --executor model", file=sys.stderr)
            return 1
        pool = _build_pool(config)
        registry = ModelRegistry(config.db_path("sigma"))
        try:
            record = registry.get(args.model)
            provider_id = record.provider if record else "ollama"
            model_label = args.model

            def executor(case):
                response = pool.complete(
                    provider_id,
                    CompletionRequest(
                        model=model_label,
                        messages=[ChatMessage("user", case.prompt)],
                        max_tokens=1024,
                    ),
                )
                return response.text
        finally:
            registry.close()
    run = suite.run(
        executor,
        model=model_label,
        provider=provider_id,
        environment=environment_fingerprint({"workspace": str(config.workspace)}),
    )
    target = Path(args.out).expanduser() if args.out else (
        config.home / "reports" / f"bench-{suite.name}-{run.started_at.replace(':', '')}.json"
    )
    run.save(target)
    if args.json:
        _print_json(run.to_dict())
    else:
        print(f"suite: {suite.name}  model: {model_label}  provider: {provider_id}")
        print(f"metrics: {run.metrics}")
        for result in run.results:
            mark = "PASS" if result.passed else "FAIL"
            print(f"  [{mark}] {result.case_id} ({result.latency_ms} ms)" + (f" - {'; '.join(result.failures)}" if result.failures else ""))
        print(f"saved: {target}")
    return 0 if run.metrics["failed"] == 0 else 1


def cmd_bench_compare(args: argparse.Namespace) -> int:
    try:
        baseline = BenchmarkRun.load(args.baseline)
        candidate = BenchmarkRun.load(args.candidate)
        comparison = compare_runs(baseline, candidate)
    except (OSError, KeyError, ValueError) as exc:
        print(f"could not compare: {exc}", file=sys.stderr)
        return 1
    if args.json:
        _print_json(comparison)
    else:
        print(f"suite: {comparison['suite']}")
        print(f"pass rate: {comparison['baseline_pass_rate']} -> {comparison['candidate_pass_rate']} ({comparison['pass_rate_delta']:+})")
        print(f"fixed: {comparison['fixed'] or '-'}")
        print(f"regressed: {comparison['regressed'] or '-'}")
        for warning in comparison["warnings"]:
            print(f"warning: {warning}")
    return 0


# ---------------------------------------------------------------------------
# commands: self-evaluation
# ---------------------------------------------------------------------------
def cmd_selfeval_create(args: argparse.Namespace) -> int:
    config = _config(args)
    store = ExperimentStore(config.db_path("experiments"))
    try:
        experiment = store.create(
            args.name, args.hypothesis, args.change or "",
            baseline=_parse_json_arg(args.baseline, "baseline"),
            candidate=_parse_json_arg(args.candidate, "candidate"),
            security_related=args.security_related,
        )
    finally:
        store.close()
    _print_json(experiment.to_dict())
    return 0


def cmd_selfeval_list(args: argparse.Namespace) -> int:
    config = _config(args)
    store = ExperimentStore(config.db_path("experiments"))
    try:
        experiments = store.list(decision=args.decision)
    finally:
        store.close()
    if args.json:
        _print_json([experiment.to_dict() for experiment in experiments])
        return 0
    for experiment in experiments:
        print(f"{experiment.id}  {experiment.decision:<14} {experiment.name}")
    if not experiments:
        print("no experiments")
    return 0


def cmd_selfeval_decide(args: argparse.Namespace) -> int:
    config = _config(args)
    store = ExperimentStore(config.db_path("experiments"))
    try:
        experiment = store.decide(
            args.experiment,
            baseline=_parse_json_arg(args.baseline, "baseline") or None,
            candidate=_parse_json_arg(args.candidate, "candidate") or None,
            metric=args.metric,
            direction=args.direction,
            min_delta=args.min_delta,
            min_samples=args.min_samples,
        )
    except (KeyError, ValueError) as exc:
        store.close()
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    finally:
        try:
            store.close()
        except Exception:
            pass
    _print_json(experiment.to_dict())
    if experiment.decision == "keep" and experiment.security_related:
        print("note: security-related change - human approval is required before applying", file=sys.stderr)
    return 0


def cmd_selfeval_snapshot(args: argparse.Namespace) -> int:
    config = _config(args)
    store = ExperimentStore(config.db_path("experiments"))
    try:
        snapshot = store.snapshot(args.files, args.dir or (config.home / "snapshots"))
    finally:
        store.close()
    _print_json(snapshot)
    return 0


def cmd_selfeval_rollback(args: argparse.Namespace) -> int:
    config = _config(args)
    store = ExperimentStore(config.db_path("experiments"))
    try:
        restored = store.rollback(args.snapshot, confirm=args.confirm)
    except (KeyError, PermissionError, FileNotFoundError) as exc:
        store.close()
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    finally:
        try:
            store.close()
        except Exception:
            pass
    print("restored: " + ", ".join(restored))
    return 0


# ---------------------------------------------------------------------------
# parser
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sigma",
        description="SIGMA CORE - model-independent autonomous AI orchestration system",
    )
    parser.add_argument("--version", action="version", version=f"sigma {__version__}")
    parser.add_argument("--config", default=None, help="path to sigma.toml (default: ./sigma.toml or $SIGMA_CONFIG)")
    sub = parser.add_subparsers(dest="command", required=True)

    # init / audit / config
    p = sub.add_parser("init", help="create SIGMA home directories and an example config")
    p.add_argument("--output", help="config file path (default: ./sigma.toml)")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("audit", help="audit the environment (read-only, secret-safe)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--network", action="store_true", help="also check outbound network")
    p.add_argument("--save", action="store_true", help="save the audit under SIGMA_HOME/audits")
    p.set_defaults(func=cmd_audit)

    p = sub.add_parser("config", help="show configuration")
    config_sub = p.add_subparsers(dest="config_command", required=True)
    p_show = config_sub.add_parser("show")
    p_show.set_defaults(func=cmd_config_show)

    # models
    p = sub.add_parser("models", help="model registry and routing")
    models_sub = p.add_subparsers(dest="models_command", required=True)
    m = models_sub.add_parser("seed", help="load model records from JSON")
    m.add_argument("--file", required=True)
    m.set_defaults(func=cmd_models_seed)
    m = models_sub.add_parser("list")
    m.add_argument("--json", action="store_true")
    m.add_argument("--provider")
    m.add_argument("--status")
    m.add_argument("--local", action="store_true")
    m.add_argument("--tools", action="store_true")
    m.set_defaults(func=cmd_models_list)
    m = models_sub.add_parser("show")
    m.add_argument("model")
    m.set_defaults(func=cmd_models_show)
    m = models_sub.add_parser("route", help="explain model routing for an objective")
    m.add_argument("objective")
    m.add_argument("--json", action="store_true")
    m.add_argument("--complexity", type=int, choices=range(1, 6))
    m.add_argument("--tools", action="store_true")
    m.add_argument("--vision", action="store_true")
    m.add_argument("--allow-unverified", action="store_true")
    m.set_defaults(func=cmd_models_route)
    m = models_sub.add_parser("probe", help="ask a provider which models it serves")
    m.add_argument("--provider", required=True)
    m.set_defaults(func=cmd_models_probe)

    # tasks
    p = sub.add_parser("task", help="inspect the persistent task graph")
    task_sub = p.add_subparsers(dest="task_command", required=True)
    t = task_sub.add_parser("create")
    t.add_argument("--title", required=True)
    t.add_argument("--description", default="")
    t.add_argument("--role", default="general")
    t.add_argument("--parent")
    t.add_argument("--max-attempts", type=int, default=2)
    t.set_defaults(func=cmd_task_create)
    t = task_sub.add_parser("list")
    t.add_argument("--json", action="store_true")
    t.add_argument("--status", choices=[status.value for status in TaskStatus])
    t.add_argument("--parent")
    t.add_argument("--limit", type=int, default=50)
    t.set_defaults(func=cmd_task_list)
    t = task_sub.add_parser("show")
    t.add_argument("task")
    t.add_argument("--events", type=int, default=20)
    t.set_defaults(func=cmd_task_show)
    t = task_sub.add_parser("stats")
    t.add_argument("--parent")
    t.set_defaults(func=cmd_task_stats)

    # plan / run
    p = sub.add_parser("plan", help="create a specialist task pipeline for an objective")
    p.add_argument("objective")
    p.add_argument("--json", action="store_true")
    p.add_argument("--executor", choices=("mock", "model"), default="mock")
    p.add_argument("--model")
    p.add_argument("--allow-unverified", action="store_true")
    p.set_defaults(func=cmd_plan)

    p = sub.add_parser("run", help="plan and execute an objective (durable, resumable)")
    p.add_argument("objective", nargs="?")
    p.add_argument("--resume", metavar="ROOT_ID")
    p.add_argument("--executor", choices=("mock", "model"), default="mock")
    p.add_argument("--model")
    p.add_argument("--allow-unverified", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_run)

    # skills
    p = sub.add_parser("skills", help="discover, audit and install skills")
    skills_sub = p.add_subparsers(dest="skills_command", required=True)
    s = skills_sub.add_parser("discover")
    s.add_argument("path")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_skills_discover)
    s = skills_sub.add_parser("audit")
    s.add_argument("path")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_skills_audit)
    s = skills_sub.add_parser("install")
    s.add_argument("path")
    s.add_argument("--dest")
    s.add_argument("--force", action="store_true")
    s.add_argument("--confirm", choices=(CONFIRM_QUARANTINE,))
    s.add_argument("--source", default="")
    s.set_defaults(func=cmd_skills_install)
    s = skills_sub.add_parser("list")
    s.add_argument("--status", choices=("enabled", "disabled", "quarantined"))
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_skills_list)
    s = skills_sub.add_parser("status")
    s.add_argument("skill")
    s.add_argument("status", choices=("enabled", "disabled", "quarantined"))
    s.set_defaults(func=cmd_skills_status)

    # memory
    p = sub.add_parser("memory", help="layered persistent memory")
    memory_sub = p.add_subparsers(dest="memory_command", required=True)
    mem = memory_sub.add_parser("put")
    mem.add_argument("--layer", required=True, choices=[layer.value for layer in MemoryLayer])
    mem.add_argument("--key", required=True)
    mem.add_argument("--content", required=True)
    mem.add_argument("--tags", default="")
    mem.add_argument("--scope", default="project", choices=("global", "project", "session"))
    mem.add_argument("--confidence", type=float, default=0.8)
    mem.add_argument("--source", default="")
    mem.set_defaults(func=cmd_memory_put)
    mem = memory_sub.add_parser("get")
    mem.add_argument("--layer", required=True)
    mem.add_argument("--key", required=True)
    mem.set_defaults(func=cmd_memory_get)
    mem = memory_sub.add_parser("search")
    mem.add_argument("query")
    mem.add_argument("--layer")
    mem.add_argument("--limit", type=int, default=10)
    mem.add_argument("--json", action="store_true")
    mem.set_defaults(func=cmd_memory_search)
    mem = memory_sub.add_parser("list")
    mem.add_argument("--layer")
    mem.add_argument("--scope")
    mem.add_argument("--limit", type=int, default=50)
    mem.add_argument("--json", action="store_true")
    mem.set_defaults(func=cmd_memory_list)
    mem = memory_sub.add_parser("export")
    mem.add_argument("--out", required=True)
    mem.set_defaults(func=cmd_memory_export)
    mem = memory_sub.add_parser("import")
    mem.add_argument("file")
    mem.add_argument("--overwrite", action="store_true")
    mem.set_defaults(func=cmd_memory_import)
    mem = memory_sub.add_parser("forget")
    mem.add_argument("--layer", required=True)
    mem.add_argument("--key", required=True)
    mem.add_argument("--purge", action="store_true")
    mem.set_defaults(func=cmd_memory_forget)

    # verification
    p = sub.add_parser("verify", help="evidence-gated capability status")
    verify_sub = p.add_subparsers(dest="verify_command", required=True)
    v = verify_sub.add_parser("report")
    v.add_argument("--json", action="store_true")
    v.add_argument("--markdown", action="store_true")
    v.set_defaults(func=cmd_verify_report)
    v = verify_sub.add_parser("set")
    v.add_argument("--capability", required=True)
    v.add_argument("--name")
    v.add_argument("--status", required=True, choices=[status.value for status in CapabilityStatus])
    v.add_argument("--evidence", action="append")
    v.add_argument("--blocked-reason")
    v.add_argument("--notes")
    v.set_defaults(func=cmd_verify_set)

    # benchmarks
    p = sub.add_parser("bench", help="reproducible benchmark harness")
    bench_sub = p.add_subparsers(dest="bench_command", required=True)
    b = bench_sub.add_parser("run")
    b.add_argument("--suite", required=True)
    b.add_argument("--executor", choices=("mock", "model"), default="mock")
    b.add_argument("--model")
    b.add_argument("--out")
    b.add_argument("--json", action="store_true")
    b.set_defaults(func=cmd_bench_run)
    b = bench_sub.add_parser("compare")
    b.add_argument("baseline")
    b.add_argument("candidate")
    b.add_argument("--json", action="store_true")
    b.set_defaults(func=cmd_bench_compare)

    # self-evaluation
    p = sub.add_parser("selfeval", help="measured experiments and config snapshots")
    self_sub = p.add_subparsers(dest="selfeval_command", required=True)
    e = self_sub.add_parser("create")
    e.add_argument("--name", required=True)
    e.add_argument("--hypothesis", required=True)
    e.add_argument("--change", default="")
    e.add_argument("--baseline", help="JSON object of metric -> number or list")
    e.add_argument("--candidate", help="JSON object of metric -> number or list")
    e.add_argument("--security-related", action="store_true")
    e.set_defaults(func=cmd_selfeval_create)
    e = self_sub.add_parser("list")
    e.add_argument("--decision")
    e.add_argument("--json", action="store_true")
    e.set_defaults(func=cmd_selfeval_list)
    e = self_sub.add_parser("decide")
    e.add_argument("experiment")
    e.add_argument("--metric", required=True)
    e.add_argument("--direction", choices=("higher", "lower"), default="higher")
    e.add_argument("--min-delta", type=float, default=0.0)
    e.add_argument("--min-samples", type=int, default=1)
    e.add_argument("--baseline")
    e.add_argument("--candidate")
    e.set_defaults(func=cmd_selfeval_decide)
    e = self_sub.add_parser("snapshot")
    e.add_argument("--files", nargs="+", required=True)
    e.add_argument("--dir")
    e.set_defaults(func=cmd_selfeval_snapshot)
    e = self_sub.add_parser("rollback")
    e.add_argument("snapshot")
    e.add_argument("--confirm", action="store_true")
    e.set_defaults(func=cmd_selfeval_rollback)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except ConfigError as exc:
        print(f"configuration error: {exc}", file=sys.stderr)
        return 2
    except (ValueError, OSError, KeyError) as exc:
        message = exc.args[0] if isinstance(exc, KeyError) and exc.args else exc
        print(f"error: {message}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        return 130


def entry() -> None:
    raise SystemExit(main())
