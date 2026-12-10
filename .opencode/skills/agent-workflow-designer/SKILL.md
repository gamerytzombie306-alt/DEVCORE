---
name: agent-workflow-designer
description: Design multi-step and multi-agent workflows — decomposition, handoffs, state passing, parallelism, review gates and failure recovery. Use when one agent is not enough, when work must be split across sessions, or when a pipeline needs to be reliable and resumable.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: ai-engineering
  devcore/version: 1.0.0
---

# Agent Workflow Designer

A workflow is reliable when every step has **one owner, one input contract, one
output artifact, and one way to fail**. Chat history is not a handoff format.

## When to use this skill

- A task is too large for one context window.
- Multiple agents work in parallel on separate modules.
- Building a repeatable pipeline (research → build → verify → publish).
- A handoff lost critical context.
- A workflow must resume after a crash or human approval.

## Required inputs

1. End goal and definition of done.
2. Decomposition candidates (by artifact, by module, by phase).
3. Which steps are independent (parallel) vs. ordered.
4. Human approval points (publishing, spending, deleting).
5. Environment: shared filesystem? branch? issue tracker?

## Workflow

### 1. Decompose by artifact, not by conversation

Each step produces a **durable artifact**:

```
research → sources/source-status.csv
spec     → docs/spec.md
build    → src/** + tests
verify   → audits/verification.md
publish  → release tag + URL
```

If a step produces only chat text, it is not a step.

### 2. Write the step contract

For each step:

```yaml
id: build-api
owner: builder-agent
inputs:
  - docs/spec.md@sha256
  - templates/api/
outputs:
  - src/api/**
  - tests/api/**
acceptance:
  - "npm test passes"
  - "no unfinished markers in src/api"
on_failure: return_to_spec | escalate
timeout: 45m
```

Contracts make the workflow testable without the model.

### 3. Choose the topology

| Topology | Use when | Risk |
| --- | --- | --- |
| Linear pipeline | steps ordered | slow, single point of failure |
| Fan-out / fan-in | independent modules | merge conflicts |
| Hierarchical | planner + workers | planner error propagates |
| Blackboard | many agents share state | race conditions |
| Human-in-the-loop | irreversible actions | latency |

Prefer linear with checkpoints. Add parallelism only where outputs do not overlap.

### 4. Design handoffs

A handoff must carry: goal, contract, artifact paths, constraints, known issues,
and what "done" means. It must NOT carry the full conversation.

```markdown
## Handoff: build-api
Goal: implement the three endpoints in docs/spec.md §4
Read first: docs/spec.md, src/api/README.md
Must not: change the schema, add dependencies without approval
Done: npm test green, coverage ≥ 80% for src/api
Open questions: rate-limit value (default 60/min)
```

### 5. Add review gates

Gate between phases where errors are cheap to catch and expensive to propagate:

- Spec gate: human or critic agent reviews before build.
- Build gate: tests + lint.
- Security gate: before publish.
- Publish gate: human approval.

A gate has a checklist and a named approver. "Self-review" is not a gate.

### 6. Handle failure

| Failure | Response |
| --- | --- |
| Step output invalid | retry once with the error appended |
| Same error twice | escalate with diagnosis |
| Merge conflict | assign a single owner to resolve |
| Timeout | checkpoint and resume, do not restart |
| Human rejects | return to the last valid checkpoint, not to zero |

Every step must be idempotent or checkpointed, so a retry does not duplicate work.

### 7. Keep state external

- Task board file (`WORKFLOW.md`) with status per step.
- Artifacts on disk with hashes.
- Decisions in ADR/notes files.
- Never rely on an agent "remembering" a previous session.

### 8. Measure the workflow

Track per run: wall clock, human interventions, retries, cost, and defect escape
rate. If a step needs intervention every time, its contract is wrong.

## Expected outputs

- A step list with contracts (inputs, outputs, acceptance, failure).
- A topology diagram.
- Handoff templates per edge.
- Gate checklists with approvers.
- A `WORKFLOW.md` state board.
- Metrics from at least one full run.

## Quality checklist

- [ ] Every step has a durable artifact.
- [ ] Contracts are machine-checkable where possible.
- [ ] No two parallel steps write the same file.
- [ ] Handoffs carry contracts, not transcripts.
- [ ] Irreversible actions have a human gate.
- [ ] Retries are idempotent or checkpointed.
- [ ] State survives process restarts.
- [ ] Intervention points are measured.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Chat-only handoff | context lost | artifact + contract |
| Parallel writes | conflicts | partition by path |
| No gate | bad spec propagates | review gate |
| Restart on failure | duplicated work | checkpoint |
| Planner overreach | impossible plan | planner validates feasibility |
| Silent partial success | missing outputs | acceptance check |

## Verification requirements

- Run the workflow twice from a clean state; same outputs.
- Kill a mid-step process; resume produces no duplicates.
- Inject a failing step; confirm escalation and no downstream corruption.
- Confirm gates block publication when a check fails.

## References

- `../../../references/handoff-template.md`
- `../../../references/workflow-state-board.md`
- `ai-agent-engineer` · `automation-engineer` · `quality-control-director`.
