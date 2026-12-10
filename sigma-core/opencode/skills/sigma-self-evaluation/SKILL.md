---
name: sigma-self-evaluation
description: Improve SIGMA's orchestration with controlled experiments - hypothesis, baseline and candidate measurements, minimum sample size, keep/revert decision, config snapshots and rollback.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Self-Evaluation

Use when changing a prompt, routing weight, workflow or skill and you want to
know whether it actually helped.

This improves the **orchestration system**, not the model's intelligence. A
prompt change does not make the underlying model smarter, and SIGMA never
claims it does.

## Workflow

1. **Hypothesis** - one sentence, falsifiable: "Cheaper model keeps quality on
   documentation tasks."
2. **Measurement** - choose one metric and a direction (`higher`/`lower` is
   better). Use the same benchmark suite for both arms, or the comparison is
   invalid.
3. **Samples** - at least 3 per arm for a toy check; more for noisy tasks.
   Small samples are labelled inconclusive.
4. **Record**:
   ```bash
   sigma selfeval create --name "<name>" --hypothesis "<h>" \
     --baseline '{"quality": [0.5, 0.5, 0.5]}' \
     --candidate '{"quality": [0.7, 0.6, 0.7]}'
   sigma selfeval decide <ID> --metric quality --min-delta 0.05 --min-samples 3
   ```
5. **Decision** - `keep` only when the improvement exceeds the minimum effect;
   `revert` on regression; `inconclusive` is a valid outcome, not a failure.
6. **Snapshot before applying** a kept change:
   `sigma selfeval snapshot --files sigma.toml --dir snapshots`
7. **Apply, re-measure, rollback** if the second measurement disagrees:
   `sigma selfeval rollback <SNAP> --confirm`.

## Rules

- Never change the metric, suite or sample set after seeing the results.
- Never compare different models or environments without recording that fact.
- Security-related changes are never applied automatically; they require a
  human decision.
- Keep the raw measurements in the experiment record.
- Distinguish "workflow improved" from "model improved". Only the first is
  something SIGMA can deliver.

## Failure modes

| Symptom | Cause | Action |
|---|---|---|
| always `inconclusive` | too few samples or threshold too high | add samples or lower `min_delta` honestly |
| improvement vanished | noise or different environment | record environment, re-run both arms |
| regression after keep | interaction with another change | rollback the snapshot, isolate variables |

## Verification

- The experiment record contains baseline, candidate, metric, n and decision.
- A kept change has a snapshot id and can be rolled back.
- The claim in the final report names the metric and the measured delta.
