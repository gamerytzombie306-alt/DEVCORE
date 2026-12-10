# TEST_REPORT

Date: 2026-12-10
Scope: DEVCORE repository, including the new `model-lab` module.

Legend for each result: **IMPLEMENTED** (test executed, passed), **AUTOMATED TESTED**
(a test in `tests/` ran and passed), **MANUALLY VERIFIED** (observed by the agent
without a scripted test), **BLOCKED** (cannot run in this environment), **NOT TESTED**
(no procedure exists).

## Automated suites (all runnable offline)

| Suite | Result | Evidence |
| --- | --- | --- |
| `python3 scripts/validate_skills.py` | 40 skills, 0 errors, 0 warnings | `skills: 40 (original: 28, imported: 12)` + `OK: 40 skills validated, 0 warning(s)` |
| `python3 scripts/check_links.py` | 111 local links, 0 broken | `local links checked: 111, remote checked: 0, broken: 0, skipped upstream-external: 1` |
| `python3 scripts/scan_secrets.py` | 269 files scanned, 0 findings | `files scanned: 269, findings: 0` |
| `python3 scripts/build_index.py --check` | up to date | `SKILL_INDEX.md is up to date` |
| `python3 scripts/build_catalog.py --check` | up to date | `SOURCE_CATALOG.md is up to date` |
| `python3 tests/test_devcore.py` | 134 passed, 0 failed | `134 passed, 0 failed` |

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

- Automated suites: **134 passed, 0 failed**.
- Behavioural checks of the new `model-lab` scripts: all run as designed
  (one clean failure expected due to missing dependencies).
- Claims of "uncensored" model behavior: **NOT TESTED** for any model; the
  `model-lab` skill requires measured evidence before making such claims.
