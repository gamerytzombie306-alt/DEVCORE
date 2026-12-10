# Architecture

SIGMA CORE is a layered orchestration system. Each layer has one job and is
replaceable without touching the others.

## Layers

```
+---------------------------------------------------------------+
| CLI / harness adapter        sigma/cli.py, __main__.py        |
+---------------------------------------------------------------+
| Orchestration                sigma/agents/orchestrator.py     |
|   Planner -> PipelineStep    sigma/agents/roles.py             |
+---------------------------------------------------------------+
| Execution                    sigma/tasks/engine.py            |
|   scheduling, retries, pause/resume/cancel, checkpointing      |
+---------------------------------------------------------------+
| Durable state                sigma/tasks/store.py             |
|   tasks, dependencies, events, checkpoints (SQLite)            |
+---------------------------------------------------------------+
| Intelligence routing         sigma/models/router.py           |
|   capability profiles, health, quota, scoring                 |
+---------------------------------------------------------------+
| Providers                    sigma/providers/*                |
|   OpenAI-compatible HTTP, mock                                |
+---------------------------------------------------------------+
| Cross-cutting                security/, memory/, skills/,      |
|                              verification/, selfeval/         |
+---------------------------------------------------------------+
```

## Data flow of one run

1. `Orchestrator.plan(objective)` creates a root task and one task per
   `PipelineStep`. Dependencies are stored as edges (`task_deps`), which are
   cycle-checked.
2. Each step's `TaskProfile` (complexity, tools, vision, context estimate) is
   routed by `ModelRouter` and the chosen model id is stored on the task.
3. `TaskEngine.run` refreshes readiness, executes ready tasks (optionally in
   parallel), retries retryable failures up to `max_attempts`, blocks
   dependants of failures, and checkpoints after every task.
4. The agent runner receives `(Task, Role)` and calls a provider with the
   role's system prompt and the task's objective/acceptance criteria.
5. Results are inspected: failed tasks, `verdict: fail|blocked`, and missing
   acceptance criteria become issues. A bounded repair round may add a
   debugger task and a retest.
6. The root task is closed as done/failed/blocked and an orchestration report
   is written as JSON.

Nothing is lost on restart: an interrupted `running` task is recovered on the
next run (retried while attempts remain, failed otherwise).

## Storage

One SQLite file may hold several components; schema versions are tracked per
component in `schema_migrations` (not SQLite's single `user_version`).

| File (under `$SIGMA_HOME/data`) | Tables |
|---|---|
| `sigma.sqlite3` | models, model_checks, model_health, quota |
| `tasks.sqlite3` | tasks, task_deps, task_events, checkpoints |
| `memory.sqlite3` | memories, memory_versions, memories_fts (FTS5) |
| `skills.sqlite3` | skills (audit record, status, performance) |
| `verification.sqlite3` | evidence, capabilities |
| `experiments.sqlite3` | experiments, config_snapshots |

WAL mode, `synchronous=NORMAL`, `busy_timeout=30s`, foreign keys on.

## Concurrency

The task engine can run several executors in parallel (`max_workers`). Database
writes stay on the calling thread: workers run only the executor callable, and
results are recorded when futures complete. Stores additionally guard their
connections with a re-entrant lock.

## Failure model

- Provider errors are classified retryable (429, 5xx, connection) or not
  (4xx). The task engine retries only retryable outcomes.
- A failed dependency blocks its dependants instead of silently skipping them.
- Health monitoring opens a cooldown after repeated provider failures, so the
  router stops choosing a sick model.
- Every state transition is an append-only event.

## Extension points

| Interface | Where | Replace with |
|---|---|---|
| `Planner` | `agents/orchestrator.py` | an LLM planner returning `PipelineStep`s |
| `Executor` | `tasks/engine.py` | any callable `Task -> TaskOutcome` |
| `Provider` | `providers/base.py` | a new API shape (Anthropic, Gemini, local runtime) |
| `AgentRunner` | `agents/orchestrator.py` | a tool-using loop instead of one completion |

The deterministic planner is the shipped default because it is explainable,
testable and needs no model call; it is not presented as an LLM planner.

## Deliberate non-goals in this build

- No web dashboard (CLI only).
- No browser/computer-use driver.
- No vector embeddings: memory search uses SQLite FTS5.
- No sandboxed code execution beyond path/command policy: running untrusted
  code still requires an external sandbox.
