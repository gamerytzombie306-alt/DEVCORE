# INSTALLATION_GUIDE

How to install and use DEVCORE, including the separate `model-lab` module.

## DEVCORE skills (OpenCode)

Project-level:

```bash
cd /path/to/your-project
mkdir -p .opencode
cp -R /path/to/DEVCORE/.opencode/skills .opencode/skills
```

Global:

```bash
mkdir -p ~/.config/opencode/skills
cp -R /path/to/DEVCORE/.opencode/skills/* ~/.config/opencode/skills/
```

Claude Code: copy into `~/.claude/skills/` or `.claude/skills/`.

## unlock skill (imported, AGPL-3.0)

`unlock` is the real Mark Kashef / Prompt Advisers skill, imported byte-identical
from https://github.com/promptadvisers/unlock (commit `80da901`) with its AGPL
licence and attribution preserved.

```bash
cp -R /path/to/DEVCORE/.opencode/skills/unlock /path/to/your-project/.opencode/skills/
# or for Claude Code / Codex:
cp -R /path/to/DEVCORE/.opencode/skills/unlock ~/.claude/skills/unlock
cp -R /path/to/DEVCORE/.opencode/skills/unlock ~/.codex/skills/unlock
```

Requirements: `git`, `uv`, Python 3.11+, and enough disk (a full model copy plus
~5 GB). `python3 .opencode/skills/unlock/scripts/doctor.py` checks the machine
before anything is downloaded. The skill edits only local downloadable models
with Heretic; it does not unlock hosted chatbots or bypass account controls.

## model-lab module

The `model-lab/` directory is a standalone module (deliberately separate from
the 40 skills in `.opencode/skills/`). It is not an agent skill; it is a set of
CLI tools plus documentation.

Structure:

```
model-lab/
├── SKILL.md
├── references/
├── scripts/
├── templates/
```

Usage (from the repository root):

```bash
# Environment check (no installs, no downloads)
python3 model-lab/scripts/check_deps.py

# List candidate models (no downloads)
python3 model-lab/scripts/discover_models.py

# Prepare an experiment (requires the model file to exist locally)
cp model-lab/templates/experiment-config.toml work/config.toml
# edit work/config.toml: model (local path), behavior, method, trials, probes
python3 model-lab/scripts/prepare_experiment.py work/config.toml
```

Requirements for the actual Heretic runs: Python >= 3.10, PyTorch >= 2.6,
and the `heretic` CLI (`pip install -U heretic-llm`). Hardware: GPU strongly
recommended (CUDA/ROCm); see `model-lab/references/hardware-requirements.md`.

## Updating

```bash
git pull
cp -R DEVCORE/.opencode/skills/<id> /path/to/project/.opencode/skills/   # for skills
# for model-lab: copy the model-lab/ directory if you use it
```

## Removing

```bash
rm -rf .opencode/skills/<skill-id>
rm -rf model-lab/   # if not needed
```
