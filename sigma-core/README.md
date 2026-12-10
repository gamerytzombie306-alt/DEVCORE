# SIGMA CORE

A model-independent AI orchestration system: a durable task engine, a
capability-aware model router, specialist agent roles, a skill supply-chain
auditor, layered memory, evidence-gated verification and measured
self-improvement - all in dependency-free Python that runs on a phone.

SIGMA CORE is not a model. It is the layer around models that decides what to
do, who does it, with which model, in what order, and how to prove the result.

- **Runs anywhere Python 3.11+ runs** - no native wheels, no SDKs, no database
  server. SQLite (with FTS5) and the standard library only.
- **Multi-provider** - OpenAI-compatible HTTP endpoints (hosted or local:
  Ollama, llama.cpp, vLLM, LM Studio), plus a deterministic mock provider for
  tests and dry runs.
- **Durable** - every task, attempt, event and checkpoint is persisted; a run
  survives a restart, pauses, resumes and cancels.
- **Evidence-first** - capability status is gated: "tested" requires a
  passing test record, "benchmark-verified" requires a recorded benchmark.
- **Fail-closed security** - command risk classification, workspace path
  confinement, secret scanning/redaction, approval gates for consequential
  actions, and quarantine for untrusted skills.

## Quick start

```bash
cd sigma-core
python3 -m sigma init                       # create ~/.sigma and ./sigma.toml
python3 -m sigma audit                     # what this machine actually provides
python3 -m sigma models seed --file config/models.example.json
python3 -m sigma models probe --provider ollama   # if Ollama is running
python3 -m sigma models route "Build a CLI parser" --json
python3 -m sigma run "Build a CLI parser" --executor mock   # no model call
python3 -m sigma run "Explain SQLite WAL" --executor model --model qwen2.5:0.5b
```

Nothing needs a paid API. If no local model is running and no provider is
configured, the `mock` executor still exercises the entire orchestration
pipeline - and clearly labels its output as mock.

## What it does

```
objective
   |
   v
Orchestrator --plans--> task graph (research -> architecture -> implementation
   |                    -> testing -> review -> security -> documentation)
   |                    each step routed to a suitable model
   v
TaskEngine --schedules--> SQLite (tasks, attempts, events, checkpoints)
   |
   v
Agent runner --calls--> provider (Ollama / hosted / mock)
   |
   v
Evidence --gates--> capability status  (designed < implemented <
                                      automated-tested < environment-verified
                                      < benchmark-verified)
```

Specialist roles: researcher, architect, senior developer, debugger, QA,
security engineer, data scientist, creative director, documentation engineer
and an explicitly adversarial reviewer.

## CLI overview

| Command | Purpose |
|---|---|
| `sigma audit` | Read-only environment audit (no secret values) |
| `sigma models seed/list/show/route/probe` | Model registry, routing explanation, live provider probe |
| `sigma plan "<objective>"` | Create a specialist pipeline without running it |
| `sigma run "<objective>" [--resume ROOT]` | Execute (or resume) a durable orchestration |
| `sigma task create/list/show/stats` | Inspect the persistent task graph |
| `sigma skills discover/audit/install/list/status` | Audit and manage Agent Skills |
| `sigma memory put/get/search/list/export/import/forget` | Layered persistent memory |
| `sigma verify report/set` | Evidence-gated capability status |
| `sigma bench run/compare` | Reproducible benchmark harness |
| `sigma selfeval create/list/decide/snapshot/rollback` | Controlled experiments |
| `sigma config show` | Effective configuration (never secrets) |

Every command has `--help`.

## What is not claimed

- No frontier model is included. Quality depends on the models you route to.
- The planner is deterministic and explainable; model-driven planning is an
  extension point, not a shipped feature.
- Browser/computer-use automation and a graphical dashboard are **not**
  implemented. They are listed as designed/blocked in [docs/STATUS.md](docs/STATUS.md).
- There is no comparison against frontier systems: that is **blocked** until a
  comparable model and an agreed benchmark suite are available. No superiority
  is claimed.
- The 0.5B local models in this environment prove plumbing and integration,
  not reasoning quality.

## Documentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) - modules, data flow, extension points
- [docs/INSTALLATION.md](docs/INSTALLATION.md) - Android/Termux, Linux, OpenCode
- [docs/STATUS.md](docs/STATUS.md) - capability status with the six labels
- [docs/SECURITY.md](docs/SECURITY.md) - threat model and controls
- [docs/RECOVERY.md](docs/RECOVERY.md) - backup, rollback, resume
- [docs/MODEL_REGISTRY.md](docs/MODEL_REGISTRY.md) - model records and routing
- [docs/BENCHMARKS.md](docs/BENCHMARKS.md) - reproducible measurement rules

## Development

```bash
python3 -m unittest discover -s tests -v
bash scripts/run_checks.sh
```

No third-party test framework is required. Tests use temporary directories and
a local HTTP stub server; they never call a paid API.

## Licence

MIT - see [LICENSE](../LICENSE).
