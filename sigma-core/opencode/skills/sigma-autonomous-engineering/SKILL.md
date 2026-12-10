---
name: sigma-autonomous-engineering
description: Run a long software objective through SIGMA's durable task engine - plan, route models, execute, test, review and resume after interruption. Use when a task spans many steps, must survive a restart, or needs evidence instead of optimistic claims.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Autonomous Engineering

Use the SIGMA runtime as the durable backbone for a multi-step engineering
objective. The runtime is at `sigma-core/`; invoke it as `python3 -m sigma`
from that directory (or `sigma` if installed).

## When to use this skill

- The objective needs more than one pass (research, design, implement, test, review).
- The session may be interrupted and must resume without redoing completed work.
- You need a record of what was attempted, with which model, and what evidence exists.
- You suspect a "done" claim that was never tested.

Do not use it for a one-line change that fits in a single tool call.

## Workflow

1. **Audit first.** `python3 -m sigma audit --json`. Know the platform, available
   tools, local model endpoints and free disk before planning work.
2. **Make models real.** `models list` / `models probe --provider <id>`. Never
   assume a model exists or is free.
3. **Plan before running.** `sigma plan "<objective>" --json` writes the task
   graph. Inspect dependencies and assigned models; adjust the objective or
   model overrides if the routing is wrong.
4. **Execute durably.** `sigma run "<objective>"` (or `--resume <ROOT_ID>`).
   The engine retries retryable failures, blocks dependants of failures and
   checkpoints after every task.
5. **Read the verdict, not the vibe.** `complete`, `incomplete` or `blocked`
   with an issue list. An `incomplete` run is not a success with a caveat.
6. **Repair with evidence.** For each issue, reproduce it, fix the cause, and
   re-run the check that failed. Do not mark a task done by editing its status.
7. **Record what you learned.** Save decisions and failures to memory, and
   record evidence before claiming a capability status.

## Rules

- A generated file is not a tested file. Run the tests.
- A mock run proves plumbing only. Label it `mock` in every report.
- Respect approval gates: a smoother run is not worth a riskier action.
- Never delete a failing test to make a suite green.
- If a checkpoint exists, resume from it instead of restarting finished work.

## Failure modes

| Symptom | Cause | Action |
|---|---|---|
| `no model selected` | empty routing default | pass `--model` or set `routing.default_model` |
| run reports `incomplete` | acceptance criteria unmet | inspect the issue list, repair the cause |
| task stuck `blocked` | a dependency failed | read the failed task's error; fix or cancel |
| repeated provider 5xx | unhealthy model/endpoint | check cooldown, probe provider, switch model |
| resumed run re-executes nothing | all tasks were done | correct: read the report instead |

## Verification

- `sigma task list --json` shows the state you expect.
- The orchestration report JSON exists under `$SIGMA_HOME/reports/`.
- Tests or checks named in the acceptance criteria were actually executed.
- Any status claim is backed by an evidence id (`sigma verify report`).
