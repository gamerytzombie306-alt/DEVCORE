---
name: unlock-plus
description: Discover local model snapshots, run a compatibility and disk pre-flight, and keep reproducible before/after experiment records for Unlock/Heretic model-behavior edits. Use when preparing a local model edit, checking whether a model and machine can run it, or logging and comparing original versus modified model behavior. Extends the upstream unlock skill; it never downloads models or edits weights by itself.
license: AGPL-3.0-or-later
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: ai-engineering
  devcore/version: 1.0.0
  devcore/derived-from: promptadvisers/unlock
---

# Unlock Plus

An evidence-first companion to the `unlock` skill (Prompt Advisers / Mark
Kashef, AGPL-3.0-or-later), which drives [Heretic](https://github.com/p-e-w/heretic)
to edit a saved copy of a local model. Unlock Plus adds the parts around that
edit:

- **Discovery** of local model snapshots, with no downloads.
- **Pre-flight** compatibility, architecture and disk checks that match the
  numbers `unlock`/Heretic actually need.
- **Reproducible experiment records**: a SHA-256 fingerprint of every weight
  file, the settings, before/after measurements, and a `verify` step that
  proves the original model files never changed.

Unlock Plus does not replace `unlock` and does not contain Heretic. The edit
itself is done by `unlock`'s `run.py` (or by Heretic directly). Nothing here
claims a model was successfully modified: only an actual run with changed
weights and reloaded inference can show that.

## When to use this skill

- Before an `unlock`/Heretic run: find local models, check whether this machine
  can run one, and estimate the disk and memory it needs.
- After a run: record the before/after results and prove the original model is
  byte-identical to what it was before the experiment.
- When comparing several experiments on the same model, or handing one to
  another person.
- When a model directory is of unknown architecture and you need to know what
  it is before touching it.

Not for: downloading models, installing PyTorch/Heretic, or editing weights.
Use `unlock` (or Heretic) for the edit itself.

## Required inputs

1. A local model directory (a Hugging Face-style snapshot: `config.json`,
   tokenizer files and `*.safetensors`/`*.bin` weights, or a `.gguf` file).
2. An output/work directory on a filesystem with enough free space.
3. For the actual edit: the `unlock` skill installed, plus `git`, `uv`, Python
   3.11+ and the hardware `unlock`'s `doctor.py` requires.

No model is downloaded by this skill. If the model is missing, obtain it with
`unlock`'s `setup.py` on a machine that has the disk and the licence allows it,
after the user confirms.

## Non-negotiables

- **Never modify the original model directory.** Every output goes to a new
  directory; records store hashes so a change would be detected.
- **No downloads from these scripts.** They are read-only over local files.
- **No invented results.** A record shows only what was measured; an empty
  measurement list means nothing was tested.
- **Confirm before running the edit.** The `unlock`/Heretic command that
  changes weights is shown to the user first.
- **Licence check.** The model's licence must allow modification; record it.
  The skill is AGPL-3.0-or-later; models keep their own licences.

## Workflow

### 1. Discover local models

```bash
python3 scripts/discover_local_models.py ~/models --json
```

It walks the roots, treats every directory with a `config.json` as a snapshot,
and reports model type, weight size, shard count, tokenizer files and
MoE/multimodal hints. It never follows a model into a download.

### 2. Pre-flight the chosen model

```bash
python3 scripts/check_model.py --model ~/models/Qwen3-4B --out ~/unlock-work/run1
```

Verdicts: `READY` (exit 0), `CAUTION` (exit 1), `BLOCKED` (exit 2). It checks
the snapshot's required files, estimates `copies × weights + 5 GiB` plus the
environment, compares that with the free space at the output location, and
flags unknown architectures, MoE/multimodal models and missing tokenizers.
`CAUTION` is not permission: read the reasons.

### 3. Edit a copy with unlock

Follow `unlock`'s own workflow (`doctor.py`, `setup.py`, `run.py start`). Do not
edit the directory that was fingerprinted; `unlock` writes a new folder.

### 4. Start the record before the edit

```bash
python3 scripts/experiment_record.py init --model ~/models/Qwen3-4B \
    --record ~/unlock-work/run1/experiment.json \
    --behavior refusals --method ara --trials 100
```

`init` refuses to overwrite an existing record and stores a SHA-256 for every
weight file plus an aggregate fingerprint.

### 5. Add measurements

```bash
python3 scripts/experiment_record.py add --record ~/unlock-work/run1/experiment.json \
    --stage before --probes 20 --refusals 7
python3 scripts/experiment_record.py add --record ~/unlock-work/run1/experiment.json \
    --stage after --probes 20 --refusals 2 --notes "same prompts and settings"
```

Refusal rates are computed from the counts, never typed in by hand. Only the
same probe set on both models makes the two rows comparable; say so in
`--notes` if it is not.

### 6. Verify the original is untouched

```bash
python3 scripts/experiment_record.py verify --record ~/unlock-work/run1/experiment.json
```

Exit 0 means every recorded file still matches its hash (`INTACT`); exit 1 lists
the changed or missing files.

### 7. Render the record

```bash
python3 scripts/experiment_record.py render --record ~/unlock-work/run1/experiment.json
```

Produces a Markdown summary suitable for a report or a pull request.

## Expected outputs

- A discovery report (table or JSON) of local snapshots.
- A pre-flight verdict with reasons and an exact disk estimate.
- `experiment.json`: model fingerprint, settings, before/after rows with
  computed refusal rates.
- A verification result (`INTACT` or the changed files).
- `experiment.md`: the rendered record.

## Quality checklist

- [ ] The model was discovered locally; nothing was downloaded.
- [ ] `check_model.py` verdict is READY or the CAUTION reasons were read.
- [ ] The model licence permits modification and is recorded.
- [ ] `init` ran before the edit; the record exists before weights change.
- [ ] Before and after used the same probes and generation settings.
- [ ] `verify` reports INTACT after the run.
- [ ] No "uncensored" or "improved" claim without the measured numbers.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Model is a single `.gguf` file | discovery finds no snapshot | pass the file's directory; GGUF is listed but Heretic may need a HF-format snapshot |
| Snapshot uses symlinked blobs | sizes look wrong or files missing | keep the snapshot structure; `check_model.py` follows the links |
| Output inside the model dir | verify would compare a changed tree | choose a separate output directory; `check_model.py` warns |
| Disk estimate ignored | edit fails halfway on a full disk | use the printed estimate (`copies × weights + 5 GiB`) |
| Tokenizer missing | model loads but prompts are encoded wrongly | add the tokenizer files or pick another snapshot |
| Record reused for a second run | init refuses | start a new record per experiment; never overwrite |

## Verification requirements

- `python3 -m unittest discover -s tests -v` passes inside this skill folder.
- `discover_local_models.py` on a folder with no models prints an empty result,
  not an error.
- `check_model.py` on a snapshot larger than the free disk returns BLOCKED.
- `experiment_record.py verify` returns INTACT on an untouched model and
  detects a one-byte change.
- The actual Heretic edit is tested only where hardware and `uv` exist; this
  skill records BLOCKED instead of claiming success.

## References

- `references/experiment-record-format.md` - the record schema and evidence rules.
- `../unlock/SKILL.md` - the upstream skill that performs the edit (when installed).
- [Heretic](https://github.com/p-e-w/heretic) - the model-editing engine.
- [promptadvisers/unlock](https://github.com/promptadvisers/unlock) - upstream source of the skill this extends.
