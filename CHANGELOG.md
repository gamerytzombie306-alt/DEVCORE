# CHANGELOG

All notable changes to DEVCORE. Format follows Keep a Changelog; versions follow
Semantic Versioning. Per-skill version bumps are recorded in the skill
frontmatter (`metadata.devcore.version`).

## [Unreleased] — 2026-12-10

### Added
- `unlock-plus` skill: extends the upstream `unlock` workflow with local model
  discovery, a disk/architecture pre-flight check and reproducible before/after
  experiment records (fingerprints, computed refusal rates, `verify`). AGPL-3.0-or-later;
  the original `unlock` stays byte-identical.
- `unlock-plus` 2.0.0: hardware-aware model-behavior lab.
  - New CLI (`scripts/unlock_plus.py`): `discover`, `diagnose`, `preflight`,
    `benchmark`, `optimize`, `verify`, `report`, `record`, `compliance`,
    `hardware`.
  - New engines: `hardware.py` (RAM/disk/accelerator), `diagnostics.py`
    (static refusal sources: config, chat template, tokenizer, generation,
    runtime filter), `benchmark_engine.py` (categorized dataset, refusal
    classification, instruction-following checks, metrics from recorded
    responses), `compliance.py` (MAXIMUM_COMPLIANCE_MODE settings, contract,
    style checks).
  - `experiment_record.py`: output-checkpoint attachment, benchmark rows,
    inference result and an evidence-gated verification status
    (`NOT_STARTED` … `MODIFIED_AND_TESTED`); `UNCENSORED_VERIFIED` is refused.
  - Benchmark dataset, compliance config and references; 84 offline tests.
- Imported the real `unlock` skill from its official public repository
  [promptadvisers/unlock](https://github.com/promptadvisers/unlock) at commit
  `80da901353651f37031cada60ecd5a6acf31237a` (AGPL-3.0-or-later, Prompt Advisers /
  Mark Kashef). Byte-identical upstream files plus `UPSTREAM.md` provenance and
  SHA-256 checksums. DEVCORE now validates 41 skills (28 original, 13 imported).
- Standalone `model-lab/` module (Heretic experiment tooling), kept separate
  from the skill library.
- Draft standalone `sigma-core/` package with its own checks.
- V2 documentation: SKILL_CATALOG.md, TEST_REPORT.md, SECURITY_SKILLS.md,
  CREATIVE_SKILLS.md, VIDEO_PRODUCTION_SKILLS.md, SOURCE_PROVENANCE.md,
  INSTALLATION_GUIDE.md, UNLOCK_INSTALLATION.md.

## [0.1.0] — 2026-12-10

First structured release: architecture, 28 original skills, 12 curated imports,
shared references, validation tooling and a verified source catalogue.

### Added — original skills (28)

Game development (8):
- `roblox-master-engineer` — server authority, remotes, DataStore, Rojo, mobile budgets.
- `viral-game-researcher` — evidence-tagged trend teardowns and design bets.
- `game-retention-engineer` — funnel cliffs, first-session design, return loops.
- `game-economy-balancer` — sources/sinks, price-in-runs, inflation alarms.
- `multiplayer-security-auditor` — remote probes, movement, trade, save tampering.
- `mobile-performance-engineer` — p95 frame budgets, draw calls, soak tests.
- `game-thumbnail-director` — one-second test, promise/reality alignment.
- `competition-strategist` — verified competitions, scope contracts, submission.


3D and creative (5):
- `blender-asset-engineer`, `3d-character-art-director`, `world-building-director`,
  `animation-pipeline-engineer`, `game-ui-ux-director`.

Engineering (3):
- `software-architect`, `api-integration-engineer`, `testing-and-debugging-engineer`.

AI and agents (2):
- `ai-agent-engineer`, `agent-workflow-designer`.

Automation (1):
- `automation-engineer`.

Business (4):
- `business-revenue-strategist`, `product-launch-engineer`,
  `marketing-and-growth-strategist`, `competition-opportunity-researcher`.

Security and quality (4):
- `security-auditor`, `dependency-auditor`, `quality-control-director`,
  `release-verifier`.

Meta (1):
- `skill-factory`.

### Added — imported skills (12)

Byte-identical imports with `UPSTREAM.md` provenance and checksums:
`roblox-networking`, `game-feel`, `blender-core`, `blender-game-optimization`,
`blender-export-pipelines`, `systematic-debugging`,
`verification-before-completion`, `security-and-hardening`,
`performance-optimization`, `create-prd`, `pricing`, `seo-audit`.

### Added — infrastructure

- 34 shared reference documents (budgets, checklists, schemas, templates).
- `scripts/validate_skills.py` — frontmatter, IDs, sections, placeholders,
  import checksums.
- `scripts/check_links.py` — local link resolution, upstream-external reporting.
- `scripts/scan_secrets.py` — pattern scan with placeholder allowlist.
- `scripts/build_index.py`, `scripts/build_catalog.py` — reproducible indexes.
- `tests/test_devcore.py` — self-tests including a negative validator test.
- `sources/source-status.csv` — 60 verified sources with decisions.
- Documentation: README, INSTALLATION, AI_INSTRUCTIONS, CONTRIBUTING, SECURITY,
  LICENSES, SOURCE_CATALOG, SKILL_INDEX.

### Published

- <https://github.com/gamerytzombie306-alt/DEVCORE> — public, tag `v0.1.0`,
  verified via the GitHub API on 2026-12-10.

### Known limitations

- Imported skills may reference sibling upstream skills not shipped here; these
  are reported as `skipped upstream-external` by the link checker.
- Retention and performance numbers are starting budgets, not universal truths.
- `sources/source-status.csv` captures stars approximately; they are a secondary
  signal and were not used to make decisions.
- No agent CLI was available in the build environment, so skill discovery was
  validated structurally, not by launching each agent.

## Unreleased

- Candidate imports: `openai/skills` (per-skill Apache-2.0),
  `nextlevelbuilder/ui-ux-pro-max-skill` (MIT, overlapping UI skills).
- Candidate new skill: competition calendar automation.
