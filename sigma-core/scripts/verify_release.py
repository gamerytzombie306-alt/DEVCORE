#!/usr/bin/env python3
"""Run release verification, record evidence and regenerate docs/STATUS.md.

This does not hand-write status claims: every non-trivial status comes from
recorded evidence produced in this run (test suite, environment audit, a real
local model call, a real benchmark run).

Usage:
    python3 scripts/verify_release.py             # tests + audit + status
    python3 scripts/verify_release.py --with-model  # also real Ollama call + benchmark
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sigma.config import load_config  # noqa: E402
from sigma.verification import CapabilityStatus, Evidence, StatusRegistry  # noqa: E402

ARTIFACTS = ROOT / "artifacts"
MODEL_ID = "qwen2.5:0.5b"


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="replace")).hexdigest()


def save(name: str, text: str) -> Path:
    ARTIFACTS.mkdir(exist_ok=True)
    path = ARTIFACTS / name
    path.write_text(text, encoding="utf-8")
    return path


def run(command: list[str], timeout: int = 900) -> subprocess.CompletedProcess:
    return subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=timeout)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-model", action="store_true", help="also call the local Ollama model and run a real benchmark")
    args = parser.parse_args()

    home = Path(os.environ.get("SIGMA_HOME", ROOT / ".sigma"))
    home.mkdir(parents=True, exist_ok=True)
    os.environ["SIGMA_HOME"] = str(home)
    config = load_config(env=dict(os.environ))
    registry = StatusRegistry(config.db_path("verification"))
    summary: dict[str, object] = {"generated_at": __import__("sigma.util", fromlist=["utc_now"]).utc_now()}

    # ---- 1. unit tests -----------------------------------------------------
    print("== unit tests")
    tests = run([sys.executable, "-m", "unittest", "discover", "-s", "tests"])
    test_output = tests.stdout + tests.stderr
    test_path = save("tests.txt", test_output)
    tests_ok = tests.returncode == 0
    test_evidence = registry.add_evidence(
        Evidence(
            kind="test",
            summary="SIGMA unit + integration test suite" + (" passed" if tests_ok else " FAILED"),
            command="python3 -m unittest discover -s tests",
            exit_code=tests.returncode,
            output_sha256=sha256(test_output),
            artifact=str(test_path),
            reproducible=True,
        )
    )
    print(f"   exit={tests.returncode} sha={test_evidence.output_sha256[:16]}")

    # ---- 2. environment audit ---------------------------------------------
    print("== environment audit")
    audit = run([sys.executable, "-m", "sigma", "audit", "--json"])
    audit_text = audit.stdout if audit.stdout.strip() else audit.stderr
    audit_path = save("audit.json", audit_text)
    audit_ok = audit.returncode == 0
    env_evidence = registry.add_evidence(
        Evidence(
            kind="environment",
            summary="Environment audit executed" + (" successfully" if audit_ok else " with errors"),
            command="python3 -m sigma audit --json",
            exit_code=audit.returncode,
            output_sha256=sha256(audit_text),
            artifact=str(audit_path),
        )
    )
    print(f"   exit={audit.returncode}")

    # ---- 3. optional real model call + benchmark --------------------------
    model_env = None
    benchmark_evidence = None
    benchmark_summary = "not run"
    if args.with_model:
        print("== real local model call")
        try:
            from sigma.providers import ChatMessage, CompletionRequest, OpenAICompatibleProvider
            from sigma.verification import BenchmarkCase, BenchmarkSuite

            provider = OpenAICompatibleProvider("ollama", "http://127.0.0.1:11434/v1", timeout_s=300)
            models = provider.list_models()
            response = provider.complete(
                CompletionRequest(
                    model=MODEL_ID,
                    messages=[ChatMessage("user", "Reply with exactly: SIGMA OK")],
                    max_tokens=16,
                    temperature=0,
                )
            )
            record = {
                "endpoint": "http://127.0.0.1:11434/v1",
                "models": models,
                "model": MODEL_ID,
                "latency_ms": response.latency_ms,
                "usage": response.usage,
                "text": response.text[:500],
            }
            model_text = json.dumps(record, indent=2)
            model_path = save("local-model-call.json", model_text)
            model_env = registry.add_evidence(
                Evidence(
                    kind="environment",
                    summary=f"Real completion from {MODEL_ID} via Ollama ({response.latency_ms} ms)",
                    command="OpenAICompatibleProvider.complete (Ollama /v1)",
                    exit_code=0,
                    output_sha256=sha256(model_text),
                    artifact=str(model_path),
                )
            )
            print(f"   ok: {response.text[:60]!r} in {response.latency_ms} ms")

            print("== real benchmark run")
            suite = BenchmarkSuite(
                "local-smoke",
                [
                    BenchmarkCase(
                        "pong",
                        "Reply with the single word: pong",
                        expect_contains=("pong",),
                        max_output_chars=200,
                    )
                ],
            )
            bench = suite.run(
                lambda case: provider.complete(
                    CompletionRequest(model=MODEL_ID, messages=[ChatMessage("user", case.prompt)], max_tokens=12, temperature=0)
                ).text,
                model=MODEL_ID,
                provider="ollama",
                environment={"platform": platform.platform(), "machine": platform.machine()},
            )
            bench_path = bench.save(ARTIFACTS / "bench-local-smoke.json")
            bench_ok = bench.metrics["failed"] == 0
            benchmark_summary = f"pass_rate={bench.metrics['pass_rate']} ({'passed' if bench_ok else 'case failed'})"
            benchmark_evidence = registry.add_evidence(
                Evidence(
                    kind="benchmark",
                    summary=f"Real 1-case local benchmark: {benchmark_summary}",
                    command=f"python3 -m sigma bench run (executor=model, model={MODEL_ID})",
                    exit_code=0 if bench_ok else 1,
                    output_sha256=sha256(json.dumps(bench.to_dict(), sort_keys=True)),
                    artifact=str(bench_path),
                )
            )
            print(f"   {benchmark_summary}")
        except Exception as exc:  # local inference is optional, never fatal
            print(f"   unavailable: {type(exc).__name__}: {exc}")
            save("local-model-call.json", json.dumps({"error": f"{type(exc).__name__}: {exc}"}, indent=2))

    # ---- 4. capability catalog and statuses --------------------------------
    code_evidence = registry.add_evidence(
        Evidence(kind="code", summary="SIGMA source tree", artifact=str(ROOT / "sigma"), reproducible=True)
    )
    tested = [test_evidence] if tests_ok else []
    base_evidence = tested if tests_ok else [code_evidence]
    base_status = CapabilityStatus.AUTOMATED_TESTED if tests_ok else CapabilityStatus.IMPLEMENTED

    tested_capabilities = [
        ("core-config-security", "Configuration and security primitives", "test_config.py, test_secrets.py, test_policy.py"),
        ("model-registry-routing", "Model registry and capability routing", "test_models.py"),
        ("provider-openai-compatible", "OpenAI-compatible provider (HTTP, retries, redaction)", "test_providers.py (local stub server)"),
        ("task-engine", "Durable task engine (persistence, retries, pause/resume/cancel)", "test_tasks.py"),
        ("agent-orchestration", "Specialist agent orchestration and bounded repair", "test_agents.py"),
        ("skill-supply-chain", "Skill discovery, audit and quarantine", "test_skills.py"),
        ("memory", "Layered versioned memory with secret rejection", "test_memory.py"),
        ("verification-benchmarks", "Evidence-gated status, quality gates, benchmark harness", "test_verification.py"),
        ("self-evaluation", "Controlled experiments and configuration rollback", "test_selfeval.py"),
        ("cli", "Command-line interface integration", "test_cli.py"),
    ]
    for capability_id, name, notes in tested_capabilities:
        registry.register(capability_id, name, notes=notes)
        registry.set_status(capability_id, base_status, evidence_ids=[item.id for item in base_evidence], notes=notes)

    # Local inference
    registry.register("local-inference", "Local inference through Ollama/OpenAI-compatible endpoint")
    if model_env is not None:
        registry.set_status(
            "local-inference", CapabilityStatus.ENVIRONMENT_VERIFIED,
            evidence_ids=[model_env.id], notes=f"Real completion from {MODEL_ID} on this device",
        )
    else:
        registry.set_status(
            "local-inference", CapabilityStatus.BLOCKED,
            blocked_reason="No reachable local model endpoint in this run (start Ollama or configure a provider)",
        )

    # Benchmark harness executed for real
    registry.register("benchmark-live", "Benchmark harness executed a real model run")
    if benchmark_evidence is not None and benchmark_evidence.exit_code == 0:
        registry.set_status(
            "benchmark-live", CapabilityStatus.BENCHMARK_VERIFIED,
            evidence_ids=[benchmark_evidence.id],
            notes=f"Real local benchmark: {benchmark_summary}. This verifies the harness, not model quality.",
        )
    elif benchmark_evidence is not None:
        registry.set_status(
            "benchmark-live", CapabilityStatus.ENVIRONMENT_VERIFIED,
            evidence_ids=[benchmark_evidence.id],
            notes=f"Harness ran; the local model failed the case ({benchmark_summary}).",
        )
    else:
        registry.set_status(
            "benchmark-live", CapabilityStatus.BLOCKED,
            blocked_reason="Real benchmark not run in this invocation (use --with-model with a local model)",
        )

    blocked_capabilities = [
        ("hosted-provider-live", "Live hosted provider", "No hosted provider credentials are configured in this environment; none were sought"),
        ("browser-computer-use", "Browser and computer use", "Not implemented in this build: requires harness integration and a UI driver"),
        ("vision-understanding", "Image and document understanding", "No vision-capable model is available locally; needs a configured multimodal provider"),
        ("frontier-comparison", "Comparison against frontier systems", "No access to a comparable frontier model or agreed benchmark suite; no superiority is claimed"),
        ("unattended-scheduling", "Unattended long-running scheduling", "Durable task state exists, but no daemon/scheduler starts work on its own"),
    ]
    for capability_id, name, reason in blocked_capabilities:
        registry.register(capability_id, name)
        registry.set_status(capability_id, CapabilityStatus.BLOCKED, blocked_reason=reason)

    registry.register("web-dashboard", "Graphical task dashboard")
    registry.set_status("web-dashboard", CapabilityStatus.DESIGNED, notes="CLI only in this build")

    # ---- 5. report ---------------------------------------------------------
    report = registry.report()
    report["evidence"] = [item.to_dict() for item in registry.list_evidence(limit=50)]
    report["run"] = {
        "tests_exit": tests.returncode,
        "audit_exit": audit.returncode,
        "local_model": model_env.to_dict() if model_env else None,
        "benchmark": benchmark_evidence.to_dict() if benchmark_evidence else None,
    }
    save("status-report.json", json.dumps(report, indent=2))

    lines = [
        "# Implementation status",
        "",
        "Generated by `python3 scripts/verify_release.py" + (" --with-model" if args.with_model else "") + "`.",
        "Statuses are evidence-gated: a label appears only when the recorded evidence supports it.",
        "",
        f"- Environment: {platform.system()} {platform.release()} ({platform.machine()}), Python {platform.python_version()}",
        f"- Unit/integration tests: {'PASS' if tests_ok else 'FAIL'} (exit {tests.returncode})",
        f"- Environment audit: {'PASS' if audit_ok else 'FAIL'} (exit {audit.returncode})",
        f"- Real local model call: {'YES' if model_env else 'NO'}",
        f"- Real benchmark run: {benchmark_summary}",
        "",
        "## Capability matrix",
        "",
        registry.render_markdown(),
        "",
        "## Evidence",
        "",
        "| Id | Kind | Summary | Artifact |",
        "|---|---|---|---|",
    ]
    for item in registry.list_evidence(limit=50):
        lines.append(f"| {item.id} | {item.kind} | {item.summary} | {item.artifact or '-'} |")
    lines += [
        "",
        "## What this does not prove",
        "",
        "- The local 0.5B models prove integration and plumbing, not reasoning quality.",
        "- There is no comparison with a frontier system; that capability is blocked, not claimed.",
        "- Browser/computer use, a web dashboard and unattended scheduling are not implemented.",
        "- Passing tests are not a proof of production readiness, and a benchmark-verified harness is not a benchmark-verified model.",
        "",
    ]
    status_path = ROOT / "docs" / "STATUS.md"
    status_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"== wrote {status_path.relative_to(ROOT)}")
    print(f"   by_status: {report['by_status']}")
    registry.close()
    return 0 if tests_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
