---
name: sigma-multi-agent-orchestration
description: Coordinate SIGMA specialist agents (researcher, architect, developer, debugger, QA, security, data scientist, creative, documentation, reviewer) on one objective with dependencies, distinct responsibilities and independent review.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Multi-Agent Orchestration

Use the specialist workforce when one perspective is not enough: a task needs
research *and* implementation *and* independent review.

## The workforce

| Role | Mission |
|---|---|
| researcher | sources, alternatives, evidence |
| architect | boundaries, data ownership, trade-offs |
| developer | production-quality implementation |
| debugger | root cause and regression evidence |
| qa | meaningful tests from acceptance criteria |
| security | threat model, permissions, dependencies |
| data-scientist | honest analysis with uncertainty |
| creative | coherent concept and direction |
| documentation | accurate, runnable docs |
| reviewer | adversarial challenge and verdict |

The reviewer must not agree by default. A pipeline where every agent says
"looks good" has produced no information.

## Workflow

1. Write the objective and its acceptance criteria once, at the root.
2. Let the planner build the graph (`sigma plan`). Required steps and optional
   steps have different priority.
3. Give each agent the same objective but its own contract and acceptance list.
4. Preserve dependencies: implementation waits for architecture; review waits
   for testing.
5. Detect conflicts: a `fail`/`blocked` verdict or an unmet acceptance item is
   an issue, not a rounding error.
6. Repair in a bounded loop (debugger + retest), then stop and report.
7. Record the final verdict: `complete`, `incomplete` or `blocked`.

## Rules

- Agents run with different models only when routing says so; record the model.
- Parallel work is safe only for independent tasks (the engine enforces edges).
- No agent may mark another agent's task done.
- Security blocks stop the pipeline; they are never auto-repaired.
- The report is the deliverable, not a chat summary.

## Failure modes

| Symptom | Cause | Action |
|---|---|---|
| every step passes instantly | mock executor or rubber-stamp reviewer | check the executor and demand evidence |
| repair loop never ends | unresolved verdict re-detected | bounded rounds; escalate with the issue list |
| conflicting results | two agents measured different things | request the command/output from both |
| pipeline too slow | 7 model calls on a tiny device | route small steps to a small model or run steps selectively |

## Verification

- `sigma run ... --json` report: verdict + issues + tasks + models.
- The root task status matches the verdict (done/failed/blocked).
- A failing reviewer run produces a repair and retest task, or an honest
  incomplete verdict.
