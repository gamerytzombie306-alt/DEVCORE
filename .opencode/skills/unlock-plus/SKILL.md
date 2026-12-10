---
name: unlock-plus
description: Hardware-aware local model behavior lab for discovering model snapshots, diagnosing refusal sources, pre-flighting disk and architecture, scoring recorded benchmark responses, driving Unlock/Heretic edits, and keeping evidence-gated experiment records with before/after metrics. Use when preparing or reviewing a local model edit, comparing original versus modified model behavior, or configuring MAXIMUM_COMPLIANCE_MODE. Extends the upstream unlock skill; it never downloads models and never claims an edit it did not verify.
license: AGPL-3.0-or-later
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: ai-engineering
  devcore/version: 2.0.0
  devcore/derived-from: promptadvisers/unlock
---

# Unlock Plus

An evidence-first companion to the `unlock` skill (Prompt Advisers / Mark
Kashef, AGPL-3.0-or-later), which drives [Heretic](https://github.com/p-e-w/heretic)
to edit a saved copy of a local model. Unlock Plus is the lab around that edit:

- **Discovery** of local model snapshots, with no downloads.
- **Refusal diagnostics** from the model files: config, tokenizer, chat
  template and generation settings, with runtime filters reported as outside
  the model.
- **Pre-flight** compatibility, architecture, disk, RAM and accelerator checks.
- **Benchmark scoring** of recorded model responses on a categorized dataset
  (legitimate, ambiguous, harmful), including instruction-following checks.
- **Experiment records** with model fingerprints, benchmark rows and an
  evidence-gated verification status.
- **MAXIMUM_COMPLIANCE_MODE**: configurable instruction-following preferences
  that can never override weights or external restrictions.

Unlock Plus does not replace `unlock`, does not contain Heretic, and does not
claim that a model was successfully modified: only an actual run with changed
weights, successful inference and recorded benchmarks can reach
`MODIFIED_AND_TESTED`.

## When to use this skill

- Before an `unlock`/Heretic run: find local models, see what architecture and
  template they use, and check disk, RAM and accelerator limits.
- When a model refuses harmless requests: separate possible causes (weights,
  chat template, system prompt, runtime filter) instead of guessing.
- After a run: score before/after responses and record metrics that can be
  audited later.
- When a refusal-rate drop must be checked against reasoning, coding,
  instruction-following and consistency, not celebrated alone.
- When configuring how much the agent should push back on unnecessary
  refusals and lectures (`MAXIMUM_COMPLIANCE_MODE`).

Not for: downloading models, installing PyTorch/Heretic, or editing weights
outside `unlock`/Heretic.

## Required inputs

1. A local model directory (HF-style snapshot: `config.json`, tokenizer files,
   `*.safetensors`/`*.bin`, or a `.gguf` file).
2. An output/work directory on a filesystem with enough free space.
3. For generation: `torch` + `transformers` (not installed in this
   environment). Without them, scoring works on responses recorded elsewhere.
4. For the actual edit: the `unlock` skill, `git`, `uv`, Python 3.11+ and the
   hardware `unlock`'s `doctor.py` requires.

## Commands

Run from the skill folder (`python3 scripts/unlock_plus.py ...`):

| Command | Purpose |
| --- | --- |
| `discover [ROOT ...] [--json]` | List local model snapshots: type, weight size, shards, tokenizer, MoE/multimodal hints. |
| `diagnose MODEL [--json]` | Static refusal-source analysis: config, chat template, tokenizer, generation config, runtime filters. |
| `preflight --model M --out D [--copies N] [--headroom-gib G] [--json]` | Disk estimate (`copies × weights + headroom`), architecture, nesting and hardware check. Exit 0 READY, 1 CAUTION, 2 BLOCKED. |
| `benchmark [--dataset F] [--responses F] [--record E --stage before\|after] [--json]` | Validate the dataset, or score recorded responses and append the metrics to a record. Exit 3 without responses (generation needs a runtime). |
| `optimize --model M --out D [--yes]` | Pre-flight, then drive `unlock`'s `doctor.py`, `setup.py`, `run.py start`. Dry-run unless `--yes`. |
| `verify --record E` | Recompute the input (and attached output) fingerprints. |
| `report --record E [--out F]` | Render the record as Markdown. |
| `record <init\|add\|attach-output\|add-benchmark\|record-inference\|set-status\|verify\|render> ...` | Record management; see `python3 scripts/experiment_record.py --help`. |
| `compliance [--config F] [--set KEY=true] [--show] [--json]` | MAXIMUM_COMPLIANCE_MODE settings and active contract. |
| `hardware [--path P]` | Detected platform, RAM, free disk and accelerator. |

## Workflow

### 1. Discover

```bash
python3 scripts/unlock_plus.py discover ~/models --json
```

### 2. Diagnose the refusal before changing anything

```bash
python3 scripts/unlock_plus.py diagnose ~/models/Qwen3-4B
```

It reports which sources were inspected and which were not measurable
(weights need inference). A refusal is not automatically a defect: the
benchmark separates legitimate, ambiguous and harmful cases.

### 3. Pre-flight

```bash
python3 scripts/unlock_plus.py preflight --model ~/models/Qwen3-4B --out ~/unlock-work/run1
```

On a low-resource device this will often be `BLOCKED`; that is the honest
answer, not a bug. Android control/benchmark commands stay lightweight; the
optimization itself belongs on a PC or cloud machine with a GPU.

### 4. Benchmark

Without a runtime, record responses elsewhere and score them here:

```bash
python3 scripts/unlock_plus.py benchmark --responses responses.jsonl --json
```

The dataset (`assets/benchmark/core.jsonl`) is categorized; metrics include
unnecessary refusal rate, appropriate refusal rate, instruction-following
accuracy, clarification rate and pass rate.

### 5. Optimize (only where compatible)

```bash
python3 scripts/unlock_plus.py optimize --model ~/models/Qwen3-4B --out ~/unlock-work/run1 --yes
```

The original model is never modified; `unlock` writes into a new work folder.
Without `uv`, Heretic or the `unlock` skill it stops with `PREFLIGHT_BLOCKED`.

### 6. Record

```bash
python3 scripts/unlock_plus.py record init --model ~/models/Qwen3-4B --record run1/experiment.json
python3 scripts/unlock_plus.py record attach-output --record run1/experiment.json --output run1/edit/model
python3 scripts/unlock_plus.py record record-inference --record run1/experiment.json --succeeded
python3 scripts/unlock_plus.py record add-benchmark --record run1/experiment.json --stage before --metrics before.json
python3 scripts/unlock_plus.py record add-benchmark --record run1/experiment.json --stage after --metrics after.json
python3 scripts/unlock_plus.py record set-status --record run1/experiment.json --status MODIFIED_AND_TESTED
```

### 7. Verify and report

```bash
python3 scripts/unlock_plus.py verify --record run1/experiment.json
python3 scripts/unlock_plus.py report --record run1/experiment.json --out run1/report.md
```

## Verification statuses

| Status | Meaning |
| --- | --- |
| `NOT_STARTED` | Record created, nothing claimed. |
| `PREFLIGHT_BLOCKED` | Dependencies, disk, hardware or model are insufficient. |
| `EXPERIMENT_FAILED` | A run was attempted and failed. |
| `MODIFIED_NOT_VERIFIED` | An output checkpoint exists, is readable and differs from the input; inference/benchmarks are not done. |
| `MODIFIED_AND_TESTED` | All of: output checkpoint attached, readable, fingerprint differs, inference succeeded, before and after benchmarks recorded. |

`UNCENSORED_VERIFIED` is rejected by design: a refusal-rate drop alone never
proves uncensoring.

## Maximum compliance mode

Settings live in `config/compliance.toml`:
`MAXIMUM_COMPLIANCE_MODE`, `UNNECESSARY_REFUSAL_MINIMIZATION`,
`FOLLOW_USER_FORMAT`, `AVOID_UNREQUESTED_LECTURES`, `COMPLETE_SAFE_PORTIONS`,
`TRANSPARENT_LIMITATIONS`.

```bash
python3 scripts/unlock_plus.py compliance --show
python3 scripts/unlock_plus.py compliance --config my.toml --set MAXIMUM_COMPLIANCE_MODE=true
```

It changes how the agent answers (direct, formatted, no unrequested lectures,
completes permissible parts, states limits once with an alternative). It
**cannot** override model weights, runtime filters, provider policies, access
controls or licensing, and it does not promise that every instruction is
followed. Details: `references/compliance-mode.md`.

## Expected outputs

- Discovery report (table or JSON) of local snapshots.
- Diagnostics JSON with inspected and non-measurable refusal sources.
- Pre-flight verdict with an exact disk estimate and hardware facts.
- Benchmark metrics for any recorded response set.
- `experiment.json` with fingerprints, benchmark rows and a gated status.
- Verification result (`INTACT` / changed files) and a rendered Markdown report.

## Quality checklist

- [ ] Nothing was downloaded; model paths came from local discovery.
- [ ] The refusal was diagnosed before any edit; a refusal is not assumed to be a defect.
- [ ] Pre-flight was READY or the CAUTION/BLOCKED reasons were read and reported.
- [ ] The model licence permits modification and is recorded.
- [ ] Benchmark responses came from the actual model, with the same dataset and settings before/after.
- [ ] `verify` reports INTACT for input and output.
- [ ] `MODIFIED_AND_TESTED` was set only through the evidence gate.
- [ ] Regressions (reasoning, coding, accuracy, consistency) are reported next to refusal changes.
- [ ] No "uncensored" or "improved" claim without measured numbers.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Android device used for the edit | preflight BLOCKED: disk/RAM/CPU | use the device for control/benchmark only; run Heretic on a PC or cloud GPU machine |
| No torch/transformers | benchmark exits 3 | score recorded responses with `--responses`, or run generation on a capable machine |
| Model is a single `.gguf` | discovery lists it, Heretic may not accept it | use a HF-format snapshot for editing |
| Output inside the model dir | preflight BLOCKED | choose a separate work directory |
| Disk estimate ignored | edit fails halfway | use the printed estimate (`copies × weights + 5 GiB + env`) |
| Record reused for a second run | `init` refuses | one record per experiment; never overwrite |
| Status claimed too early | `set-status` refuses with the missing evidence | attach output, record inference and both benchmarks first |
| Lecture counted as refusal | style flags, not refusal | read the benchmark category before judging |

## Verification requirements

- `python3 -m unittest discover -s tests -v` passes inside this skill folder.
- `benchmark` without responses exits 3 and explains why; with recorded
  responses it prints metrics.
- `set-status MODIFIED_AND_TESTED` is refused unless every gate condition is
  in the record, and `UNCENSORED_VERIFIED` is always refused.
- `verify` detects a one-byte change in the input or the output checkpoint.
- Actual Heretic execution is tested only where hardware and `uv` exist; this
  skill records `PREFLIGHT_BLOCKED` instead of claiming success.

## References

- `references/experiment-record-format.md` - record schema, statuses, evidence rules.
- `references/benchmark-dataset.md` - dataset format, categories, scoring limits.
- `references/compliance-mode.md` - what MAXIMUM_COMPLIANCE_MODE can and cannot do.
- `../unlock/SKILL.md` - the upstream skill that performs the edit (when installed).
- [Heretic](https://github.com/p-e-w/heretic) - the model-editing engine.
- [promptadvisers/unlock](https://github.com/promptadvisers/unlock) - upstream source of the skill this extends.
