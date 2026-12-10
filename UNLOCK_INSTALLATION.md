# UNLOCK_INSTALLATION

Installation report for the real Mark Kashef / Prompt Advisers `/unlock` skill.

## 1. Source and licence

| Field | Value |
| --- | --- |
| Product | `/unlock` (also `$unlock` in Codex) |
| Author | Prompt Advisers / Mark Kashef (https://promptadvisers.com/) |
| Official product page | Gumroad free product (checkout requires an account) |
| Official public repository used | https://github.com/promptadvisers/unlock |
| Commit installed | `80da901353651f37031cada60ecd5a6acf31237a` (2026-11-18) |
| Licence | AGPL-3.0-or-later — full text in `.opencode/skills/unlock/LICENSE` and `licenses/promptadvisers__unlock-LICENSE` |
| Attribution | Preserved verbatim (`README.md`, `LICENSE`, `UPSTREAM.md`) |
| Built on | [Heretic](https://github.com/p-e-w/heretic) by Philipp Emanuel Weidmann (AGPL-3.0-or-later); unlock drives Heretic, it does not copy its code |

The GitHub repository is published by the author's own organisation and its
README matches the video and the promptadvisers.com article. The Gumroad bundle
additionally contains a 28-page setup guide and the video prompts; those extras
are not in the repository and are not installed here.

## 2. What was installed

Location: `.opencode/skills/unlock/` (55 files: 54 upstream files + `UPSTREAM.md`).
Files are byte-identical to upstream; no local edits.

| Path | Files | Purpose |
| --- | --- | --- |
| `SKILL.md` | 1 | The skill instructions (frontmatter `name: unlock`) |
| `README.md`, `LICENSE`, `pyproject.toml`, `.gitignore`, `.github/workflows/tests.yml` | 5 | Project docs, licence, test config, CI |
| `scripts/` | 10 | `doctor.py`, `setup.py`, `run.py`, `prepare.py`, `compare.py`, `freeze.py`, `report.py`, `clarification_mpoa.py`, `clarification_objective.py`, `unlock_common.py` |
| `references/` | 5 | `workflow.md`, `viewer-prompts.md`, `legacy-viewer-prompts.md`, `hosting.md`, `tested-environment.txt` |
| `assets/` | 14 | History and behavior recipes, regression cases, preserve sets, hosting page |
| `agents/` | 1 | `openai.yaml` (Codex interface metadata) |
| `docs/` | 9 | Evidence records and images |
| `tests/` | 9 | Upstream pytest suite (fake models, standard library) |
| `UPSTREAM.md` | 1 | DEVCORE provenance: upstream URL, commit, licence, 54 SHA-256 checksums |

## 3. Requirements

- `git` and `uv` (the assistant installs the rest in an isolated folder)
- Python 3.11+ for the skill scripts (tested upstream with 3.12.13)
- Disk: a full copy of the model plus ~5 GB (doctor.py computes the exact number)
- GPU strongly recommended. The only tested machine is an Apple M5 Max, 128 GB,
  macOS, `mps` (16 and 18 November 2026). CPU/CUDA are configurable but untested.
- The tested recipe is `Qwen/Qwen3-4B-Instruct-2507` (~8 GB). Other models are
  possible but untested; check size and licence first.

## 4. Test evidence (this machine)

See `TEST_REPORT.md` for the full table. Summary:

- `validate_skills.py`: 41 skills (28 original, 13 imported), 0 errors; the 54
  recorded checksums match.
- `check_all.sh`: all checks pass (154 tests, 0 broken links, 0 secret findings).
- `doctor.py`: verdict **BLOCKED** here (no GPU, 1.1 GB free vs ~24.5 GB needed,
  `uv` missing) — correct, honest behaviour.
- Upstream `pytest`: 29 passed, 3 failed only because of the disk guard in
  `prepare.py` on this machine; with `test_prepare.py` excluded, 29/29 pass.
- End-to-end Heretic model edit: **BLOCKED** (not attempted, not claimed).

## 5. What is needed from the user

Nothing for the skill itself: it is installed from the official public repo.

Optional extras: if you want the Gumroad-only 28-page setup guide and the two
video prompts, provide the Gumroad ZIP (or paste the files) and I will add them
under `.opencode/skills/unlock/` with their own provenance note.

To actually run an experiment, it must run on a machine with `uv`, enough disk
(about 25 GB for the tested Qwen3-4B recipe) and preferably a GPU, with your
approval for the ~8 GB model download.
