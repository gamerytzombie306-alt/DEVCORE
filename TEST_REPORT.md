# TEST_REPORT

Date: 2026-12-10
Scope: DEVCORE repository, including the imported `unlock` skill, the `model-lab` module and `sigma-core`.

Legend for each result: **IMPLEMENTED** (test executed, passed), **AUTOMATED TESTED**
(a test in `tests/` ran and passed), **MANUALLY VERIFIED** (observed by the agent
without a scripted test), **BLOCKED** (cannot run in this environment), **NOT TESTED**
(no procedure exists).

## Automated suites (all runnable offline)

| Suite | Result | Evidence |
| --- | --- | --- |
| `python3 scripts/validate_skills.py` | 41 skills, 0 errors, 0 warnings | `skills: 41 (original: 28, imported: 13)` + `OK: 41 skills validated, 0 warning(s)` |
| `python3 scripts/check_links.py` | 130 local links, 0 broken | `local links checked: 130, remote checked: 0, broken: 0, skipped upstream-external: 1` |
| `python3 scripts/scan_secrets.py` | 323 files scanned, 0 findings | `files scanned: 323, findings: 0` |
| `python3 scripts/build_index.py --check` | up to date | `SKILL_INDEX.md is up to date` |
| `python3 scripts/build_catalog.py --check` | up to date | `SOURCE_CATALOG.md is up to date` |
| `python3 tests/test_devcore.py` | 154 passed, 0 failed | `154 passed, 0 failed` |

The self-test includes: `py_compile` on every Python file, structural skill
checks (SKILL.md presence, frontmatter), structural checks for the
`model-lab` standalone module (SKILL.md, scripts, references, templates;
model-lab must stay outside `.opencode/skills/`), and a negative test proving
the validator rejects a malformed skill.

## model-lab module script behaviour (executed 2026-12-10)

| Check | Result | Evidence |
| --- | --- | --- |
| `model-lab/scripts/check_deps.py` | MANUALLY VERIFIED (3 of 4 items fail as expected) | Output: `ok python Python 3.14.10`, `fail torch torch not installed`, `fail gpu torch not installed; cannot detect GPU`, `fail heretic_cli heretic CLI not found`. Exit code 1 because required items are missing in this environment. |
| `model-lab/scripts/discover_models.py` | IMPLEMENTED | Lists 15 curated Hugging Face model IDs and finds no local model files under `model-lab/models/`. Downloads nothing. |
| `model-lab/scripts/prepare_experiment.py` (with template, no model) | MANUALLY VERIFIED (fails cleanly) | `FAIL model not found locally: /path/to/model.bin ...` + manifest JSON with `status: model_missing`. |
| `model-lab/scripts/prepare_experiment.py` (with a dummy local model) | IMPLEMENTED | Copied the dummy file into the work dir, recorded SHA-256 `3eb883298ede886f8f34e4dce3fd1323680ad76626ffb08c1ca90d487fe11c63`, wrote `work/manifest.json` with `status: prepared`. Exit code 0. |

## sigma-core package checks (executed 2026-12-10)

`sigma-core/` is a draft standalone package (MIT, version 0.1.0). Its own
check script requires no third-party tools.

| Check | Result | Evidence |
| --- | --- | --- |
| `sigma-core/scripts/run_checks.sh` | IMPLEMENTED | `All SIGMA checks passed.` — compileall of `sigma`, `tests`, `scripts`; `unittest` discovery of `tests`; skill self-audit of the 5 bundled sigma skills (all `approved`, 0 quarantined); CLI smoke with mock executor (`audit`, `models seed`, `run`). |

## unlock skill (imported 2026-12-10)

Source: https://github.com/promptadvisers/unlock, commit
`80da901353651f37031cada60ecd5a6acf31237a`, AGPL-3.0-or-later.
Installed at `.opencode/skills/unlock/` (54 upstream files + `UPSTREAM.md`).

| Check | Result | Evidence |
| --- | --- | --- |
| DEVCORE discovers it | AUTOMATED TESTED | `validate_skills.py`: 41 skills (28 original, 13 imported), 0 errors; `SKILL_INDEX.md` lists `unlock`; `UPSTREAM.md` checksums verified by the validator (54 files). |
| Instructions load | AUTOMATED TESTED | `SKILL.md` frontmatter `name: unlock` parses; body read and contains the 5-command workflow and the non-negotiable rules. |
| Dependencies identified | MANUALLY VERIFIED | `doctor.py` on this machine: `git 2.56.1, uv missing, python 3.14.10`; Heretic not set up; Qwen3-4B not downloaded (8.0 GB). Requires git, uv, Python 3.11+, PyTorch/transformers/Heretic (installed by `setup.py`). |
| Machine compatibility check | MANUALLY VERIFIED (correctly BLOCKED) | `doctor.py` verdict: **BLOCKED** — no GPU, only 1.1 GB free (needs ~24.5 GB), `uv` missing. Exit code 2. |
| Upstream test suite | AUTOMATED TESTED (29/32) | `pytest 9.2.0`: 29 passed; 3 failed only in `test_prepare.py` because `prepare.py`'s disk guard rejects this machine (1.0 GB free vs ~24.5 GB needed). Excluding `test_prepare.py`: 29/29 pass. |
| Heretic edit end-to-end | BLOCKED | No `uv`, no torch/heretic, no GPU, insufficient disk. Not attempted, not claimed. |
| Experiment preparation | BLOCKED (real model) | `prepare.py` runs and correctly refuses: "Not enough free disk". Unit-level prepare tests are the 3 disk-blocked cases above. No model was downloaded. |
| model-lab intact | AUTOMATED TESTED | `test_devcore.py` model-lab structure checks pass; `model-lab/` files unchanged. |
| Existing 40 skills intact | AUTOMATED TESTED | 41 skills validate with 0 errors; full `check_all.sh` passes (154 tests). |

## unlock-plus skill (built 2026-12-10)

Original extension of the `unlock` workflow (AGPL-3.0-or-later). Source files:
`.opencode/skills/unlock-plus/`.

| Check | Result | Evidence |
| --- | --- | --- |
| Upstream test suite | AUTOMATED TESTED | `python3 -m unittest discover -s tests -v` inside the skill: **21 tests, OK**. |
| Discovery | AUTOMATED TESTED | Finds HF snapshots (flat and nested), ignores non-model dirs, empty roots return `[]`, missing roots are skipped with a message. |
| Pre-flight | AUTOMATED TESTED | READY on a valid snapshot; BLOCKED on missing weights, insufficient disk and nested output; CAUTION on unknown family and missing tokenizer; exit codes 0/1/2. |
| Records | AUTOMATED TESTED | init fingerprints both shards, refuses to overwrite, computes 35.0%/10.0% refusal rates, `verify` INTACT then CHANGED after a one-byte edit and after an added shard, render contains the measured-only claim. |
| Live CLI demo | MANUALLY VERIFIED | On a fake 2-shard snapshot: discovery table, `BLOCKED` disk verdict (0.99 GiB free vs 7.79 GiB needed), record with aggregate SHA-256, INTACT verify, rendered Markdown. |
| Heretic edit | BLOCKED | Same environment limits as `unlock` (no `uv`, no GPU, 1.0 GB free). Not attempted. |

## unlock-plus 2.0 (upgraded 2026-12-10)

Hardware-aware model-behavior lab at `.opencode/skills/unlock-plus/`.
Upstream `unlock` unchanged (verified: empty `git diff` against its import commit).

| Check | Result | Evidence |
| --- | --- | --- |
| Offline unit + integration tests | AUTOMATED TESTED | `python3 -m unittest discover -s tests`: **84 tests, OK** (hardware, benchmark engine, compliance, record status gate, CLI). |
| CLI commands | AUTOMATED TESTED | discover, preflight, diagnose, benchmark, optimize (dry-run), verify, report, record, compliance, hardware each have tests in `tests/test_cli.py`. |
| Status gate | AUTOMATED TESTED | `MODIFIED_AND_TESTED` refused until output attached+readable+different, inference succeeded and both benchmarks exist; `UNCENSORED_VERIFIED` always refused. |
| Negative tests | AUTOMATED TESTED | insufficient disk, unreadable output, identical output, failed inference, unknown status, duplicate dataset ids, bad check types, unknown compliance keys. |
| Live demonstration | MANUALLY VERIFIED | Fake 2-shard snapshot: discovery, static diagnostics (5 sources), preflight BLOCKED (0.97 GiB free vs 7.79 GiB), benchmark on hand-written demo responses (14/14 scored), optimize PREFLIGHT_BLOCKED, record with fake modified checkpoint `MODIFIED_NOT_VERIFIED`, gate refused `MODIFIED_AND_TESTED` (no inference), verify INTACT. |
| Real model inference / Heretic edit | BLOCKED | No torch/transformers, no uv/heretic, no GPU, ~1 GiB free disk, ~2.8 GiB RAM (Tecno Spark 4 class device). No model was downloaded or modified. |

## Blocked tests (cannot run in this environment)

| Test | Reason |
| --- | --- |
| Heretic end-to-end run (any config) | `heretic` CLI not installed; installing it would require `pip install -U heretic-llm` plus PyTorch 2.6+ and a GPU. This environment has no GPU. |
| Model download / ablation of Qwen | Model files are large (~8 GB for 4B); no disk-space approval obtained; the module forbids downloads without explicit user confirmation. |
| Blender animation / video render | Blender not installed. |
| /unlock skill extraction | The Gumroad product archive is not available (requires purchase/download). Blocked. |
| External API tests (web research for models) | No network access from scripts by design; the module records the need for external research to be done by the agent. |

## Not tested

- Every skill's full workflow execution (only structure, frontmatter and link
  resolution are validated automatically).
- Cross-domain workflow tests (no V2 domain skills implemented yet beyond
  `model-lab`).

## Summary

- Automated suites: **154 passed, 0 failed**.
- Behavioural checks of the new `model-lab` scripts: all run as designed
  (one clean failure expected due to missing dependencies).
- Claims of "uncensored" model behavior: **NOT TESTED** for any model; the
  `model-lab` skill requires measured evidence before making such claims.
