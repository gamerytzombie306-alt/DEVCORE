# Installation

## Requirements

- Python **3.11+** (this build was developed and tested on Python 3.14.10).
- Git (to clone/update).
- No third-party Python packages. No GPU. No database server.
- About 50 MB of disk for the code, databases and artifacts (a local model is
  much larger and is managed by Ollama or another runtime).

## Generic Linux / macOS

```bash
git clone https://github.com/gamerytzombie306-alt/DEVCORE.git
cd DEVCORE/sigma-core
python3 -m sigma --version
python3 -m unittest discover -s tests -v
```

Optional console entry point (needs pip/setuptools in your environment):

```bash
python3 -m pip install -e .
sigma --version
```

Without installation, every example works as `python3 -m sigma ...` from the
`sigma-core` directory.

## Android (Termux / AntiGem built-in Linux)

The AntiGem app already provides a Linux environment with Python. If you are in
plain Termux:

```bash
pkg update
pkg install python git
```

Then use the same commands as above. Keep project files under your home
directory, not `/tmp` (Android may not provide a usable `/tmp`). SQLite and
`sqlite3` are part of the Python standard library here.

Check what the device actually provides:

```bash
python3 -m sigma audit
```

The audit is read-only and never prints secret values.

## Configuration

```bash
cp config/sigma.example.toml sigma.toml
```

`sigma.toml` is discovered in the current directory, or pass `--config PATH`.
Environment variables override the file:

| Variable | Meaning |
|---|---|
| `SIGMA_HOME` | state directory (default `~/.sigma`) |
| `SIGMA_WORKSPACE` | workspace root for relative paths |
| `SIGMA_CONFIG` | config file path |
| `SIGMA_DEFAULT_MODEL` | default model id |

**Never put credentials in `sigma.toml`.** Providers reference an environment
variable *name* via `api_key_env`; the value stays in your shell environment.
SIGMA rejects values that do not look like environment variable names.

## Local models (Ollama)

```bash
ollama serve            # usually already running
ollama pull qwen2.5:0.5b
```

The example config points at `http://127.0.0.1:11434/v1`. Register what is
actually installed, then check:

```bash
python3 -m sigma models probe --provider ollama
python3 -m sigma models route "explain a stack trace"
```

`config/models.example.json` contains only models observed on this machine,
with unmeasured quality scores left as `null`. Do not copy invented benchmark
numbers into the registry.

## Hosted providers

```toml
[providers.openai]
kind = "openai_compatible"
base_url = "https://api.openai.com/v1"
api_key_env = "OPENAI_API_KEY"
```

```bash
export OPENAI_API_KEY=...   # in your shell, never in a file tracked by git
```

Any OpenAI-compatible endpoint works (vLLM, LM Studio, llama.cpp server,
OpenRouter, ...). Availability and pricing are provider- and account-specific;
SIGMA does not assume free access.

## OpenCode / AntiGem integration

OpenCode loads skills from `.opencode/skills/<id>/SKILL.md` and agents from
`.opencode/agents/`. Copy the SIGMA-provided files into your project:

```bash
mkdir -p .opencode
cp -R /path/to/DEVCORE/sigma-core/opencode/skills/* .opencode/skills/
cp -R /path/to/DEVCORE/sigma-core/opencode/agents/* .opencode/agents/
```

Restart the OpenCode session afterwards. Skills are selected by their
description; agents appear as subagents. The DEVCORE repository itself already
ships 40 general engineering skills under `.opencode/skills/`.

AntiGem uses the same skills directory layout, so the same copy step works. The
SIGMA Python runtime runs in the app's Linux environment; the CLI is the
interface.

## Verifying an installation

```bash
python3 -m sigma audit --json
python3 -m sigma models list
python3 -m sigma run "smoke test" --executor mock
python3 -m unittest discover -s tests
```

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `no models registered` | `sigma models seed --file config/models.example.json` |
| `no model selected` | pass `--model`, or set `routing.default_model` |
| connection error to Ollama | `ollama serve` is not running or the port differs |
| `model unverified` in routing | mark the record `available` after a real probe, or `--allow-unverified` |
| disk full | remove old reports/artifacts; the audit shows free space |
| database version error | the DB was written by a newer SIGMA build; use that build or restore a backup |

## Uninstall

Remove the checkout and, if you want to delete all state, `$SIGMA_HOME`
(default `~/.sigma`). Back it up first if it contains project memory.
