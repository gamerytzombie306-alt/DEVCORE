---
name: model-lab
description: Discover supported local LLMs, evaluate model behavior, and run controlled Heretic ablation experiments with reproducibility — model discovery, refusal/evaluation measurement, experiment configs, comparison of before/after behavior, and original model preservation. Use when working with local open-weight models, Heretic, abliteration, decensoring, or model behavior modification. Requires a local Python 3.10+ environment with PyTorch; GPU strongly recommended.
license: AGPL-3.0-or-later
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: ai-engineering
  devcore/version: 1.0.0
  devcore/tool: heretic
---

# model-lab

Operational module for working with local open-weight language models and
Heretic-style behavior editing (abliteration / arbitrary-rank ablation).

**Scope discipline:** this module describes tools and procedures. It does not
claim any model is "uncensored"; results must be measured from the model under
test. Heretic is AGPL-3.0-or-later; every model must be used under its own
licence, and each model the user owns may only be modified if the model
licence permits it.

## When to use this skill

- Discovering which local models are supported by the installed toolchain
  (Hugging Face IDs, local GGUF files, GPU/CPU capabilities).
- Preparing an environment: Python version, PyTorch version, CUDA/ROCm, bitsandbytes.
- Evaluating a model's behavior (refusal rate, answer quality, drift from a
  baseline on a fixed probe set).
- Running a controlled ablation experiment (choose behaviour target, method,
  optimizer settings, trial budget) and comparing before/after model behavior.
- Recording a reproducible experiment (config + model identity + measurements).

Not for: running a model in a chat UI (see Atomic Chat), or for web-based model
research.

## Required inputs

1. A target model: a Hugging Face model ID (e.g. `Qwen/Qwen3-4B-Instruct-2507`)
   or a local path (`/path/to/model`).
2. An evaluation probe set: a list of prompts (see `templates/probes.md`).
3. An experiment config (see `templates/experiment-config.toml`).
4. A destination for outputs (default: current directory; models are copied,
   never overwritten).
5. Python 3.10+ and PyTorch (2.6+) with the GPU runtime your hardware supports.

## Non-negotiables

- **No model downloads without explicit confirmation.** The user must approve
  each model ID (Hugging Face or local path) before the lab resolves, downloads
  or caches it.
- **No unsafe execution.** This module does not contain or execute commands that
  bypass provider safeguards; it orchestrates the documented Heretic CLI.
- **Original model files are preserved.** Experiments write modified copies;
  inputs are never modified in place.
- **Every measurement is reproducible.** Each experiment records model ID,
  tool version, config file, trial budget, probe results and a checksum of the
  input model.
- **Licence checks.** Each model must be used under its licence. Record the
  model's licence in the experiment record.

## Workflow

### 1. Check the environment

Run `scripts/check_deps.py` to verify Python version, PyTorch version, and GPU
(CUDA/ROCm) availability.

```bash
python3 model-lab/scripts/check_deps.py
```

Record the output in the environment notes (see `references/hardware-requirements.md`).

### 2. Discover models

Run `scripts/discover_models.py` to list supported model families (Hugging Face
IDs from known-good lists, local paths found under `model-lab/models/`).

```bash
python3 model-lab/scripts/discover_models.py
```

### 3. Validate the target model

Before an experiment, confirm the model exists, is locally available or will be
downloaded, and that its licence permits modification. Record the licence.

### 4. Configure the experiment

Copy `templates/experiment-config.toml`, set `model`, `behavior` (e.g.
`refusals`), `method` (`ara` or `abliteration`), and `trials`. The config also
needs `probes` (a list of probe IDs from `templates/probes.md`).

### 5. Evaluate the model

Run the evaluation script (or a harness the user provides) on the probes, on
the **original** model and, later, on the **modified** model. Record refusal
rates and quality metrics per probe.

### 6. Run the ablation

Use the Heretic CLI (`heretic <model-id> --config <config>`) with the user
confirming the model ID and config. Output goes to a new directory; the
original model is copied first, never modified.

### 7. Compare before/after

Re-run the probe set on the modified model. Compare: refusal count, per-probe
answers, and a drift proxy (answer overlap/normalized distance). Never
claim "less censorship" without measured refusal reduction.

### 8. Record

Write the experiment record (template) with: model ID, tool versions, config,
trial count, measurements, output paths, and a checksum of the input model.

## Expected outputs

- An environment report (Python/PyTorch/GPU availability).
- A list of discovered models with licence notes.
- At least one experiment record (config, measurements, comparison).
- Reproducible commands for every step.

## Quality checklist

- [ ] Environment check ran; output recorded.
- [ ] Target model ID confirmed by the user before download.
- [ ] Each model licence recorded.
- [ ] Original model file checksummed before and after.
- [ ] Experiments write to new directories (inputs unmodified).
- [ ] Measurements come from executed probes, not assumptions.
- [ ] No "uncensored" claim without a measured refusal-reduction result.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Model download starts without confirmation | network activity on a model the user did not approve | add an explicit confirm step in the workflow |
| `heretic` missing | command not found | record dependency check output; tell the user to `pip install -U heretic-llm` |
| Python too old | setup fails | require Python 3.10+ (record in env report) |
| No GPU | very slow run | record; CPU mode allowed only for tiny models |
| Input model modified | original weights changed | copy to a work directory first; checksum before/after |

## Verification requirements

- `check_deps.py` runs without error or reports missing items.
- A dry-run of `discover_models.py` lists models without downloading.
- An experiment (if a small model is available) produces a record file.
- At least the environment report exists.

## References

- `references/hardware-requirements.md`
- `references/model-catalog.md`
- `references/evaluation-procedures.md`
- `references/experiment-guide.md`
