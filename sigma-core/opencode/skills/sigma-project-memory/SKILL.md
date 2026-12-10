---
name: sigma-project-memory
description: Persist and retrieve project context in SIGMA's layered memory - preferences, project facts, decisions, task history, verified knowledge, failures - with versioning, search and secret rejection.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Project Memory

Use when context must survive a restart or a new chat: decisions, constraints,
verified facts, recurring failures and user preferences.

## Layers (one topic each)

| Layer | Store |
|---|---|
| `user_preference` | how the user wants work done |
| `project` | durable facts about this project |
| `decision` | a choice **and its reason** |
| `task_history` | what was attempted and the outcome |
| `knowledge` | verified technical facts |
| `failure` | a failure, its cause and the fix |
| `skill_registry` | installed skill facts |
| `model_performance` | measured model behaviour |

Keys are stable and specific (`routing-decision`, `android-sqlite-limit`), not
`notes`.

## Workflow

1. Before asking the user to repeat something, search:
   `sigma memory search "<topic>"`.
2. Write only what a future chat could not get from the code or git:
   `sigma memory put --layer decision --key <k> --content "<fact. Reason.>"`
3. Update by writing the same layer+key: the old version is kept.
4. Forget when it stops being true: `sigma memory forget --layer <l> --key <k>`
   (soft) or `--purge` (hard).
5. Export before risky migrations: `sigma memory export --out memory.json`.

## Rules

- **Never store credentials.** The store rejects secret-shaped content; do not
  try to encode around it.
- One topic per memory. Split unrelated facts.
- Write dates and versions, not "recently" or "the latest".
- A memory can be stale: verify against the code before relying on it.
- Do not store file contents or anything git already records.

## What not to save

- Steps of the current task.
- Speculation presented as fact.
- Personal data that is not needed for operation.
- Web claims the user has not confirmed.

## Failure modes

| Symptom | Cause | Action |
|---|---|---|
| `refused: ... secret-like` | content contains a token | remove the value, keep the variable name |
| search returns nothing | FTS tokenization or wrong layer | try a distinctive word, drop the layer filter |
| memory contradicts code | outdated fact | update or forget it |

## Verification

- `sigma memory get --layer <l> --key <k>` returns the expected version.
- `sigma memory search "<distinctive word>"` finds it.
- No secret appears in `sigma memory export --out -` output (the store would
  have rejected it at write time).
