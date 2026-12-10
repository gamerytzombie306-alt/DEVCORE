---
name: sigma-model-routing
description: Choose and explain which model runs a task in SIGMA - capability profiles, context fit, latency/cost priorities, health cooldowns and quota - without pretending a model exists or is free.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Model Routing

Use when a task must run on the best available model, when a provider is
failing, or when someone asks "why did it pick that model?".

## Facts you must establish

- What models are registered (`sigma models list`).
- Which are actually reachable (`sigma models probe --provider <id>`).
- Context window, tool/vision support, cost, licence - from the registry record,
  which cites a source.
- Today's token budget (`[core] daily_token_budget`).

An unmeasured quality score is `null`, not a guess. Routing treats it as
neutral.

## Workflow

1. Describe the task to the router: `sigma models route "<objective>" --json`.
2. Read `selected`, `fallbacks`, `eligible` (scores + reasons) and `rejected`
   (why). If the choice is wrong, fix the *inputs*: register the model, correct
   its capabilities, deny it, or force one with `--model`.
3. For headed work, set priorities in the profile (latency vs cost) rather than
   hard-coding a model.
4. When a provider fails repeatedly, health opens a cooldown; do not fight it -
   probe and switch.
5. Record the decision in memory (`decision` layer) with the reason.

## Rules

- Never invent `available`, `free` or benchmark numbers for a model.
- Never route a vision task to a text-only model to "see what happens".
- `--allow-unverified` is an explicit risk decision, not a default.
- A forced model bypasses ranking but is still recorded.
- Cost is estimated from registered per-1K prices; quota is tracked per day.

## Failure modes

| Symptom | Cause | Action |
|---|---|---|
| `none` selected | no model satisfies tools/vision/context/status/quota | check rejected reasons |
| context error at runtime | estimate too low or registry wrong | raise `estimated_input_tokens`, verify context window |
| model times out | slow model or device | lower max tokens, prefer `fast`, split the task |
| sudden switch to a worse model | cooldown after failures | probe the provider, fix, reset health if justified |

## Verification

- The explanation lists at least one rejected model with a concrete reason
  (or the registry has only one model).
- The selected model's record supports every required capability.
- After a real call, `model_health` and `quota` reflect the outcome.
