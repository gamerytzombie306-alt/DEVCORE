# DEVCORE

A curated, extensible AI skills and engineering knowledge library for game
development, software engineering, AI agents, 3D design, automation, business,
marketing, security and creative production.

DEVCORE is built to be loaded by [OpenCode](https://opencode.ai), AntiGem and any
Agent Skills–compatible coding agent. It is not a prompt dump: every original
skill defines triggers, a workflow, expected outputs, a quality checklist, failure
modes and verification requirements.

**Repository:** <https://github.com/gamerytzombie306-alt/DEVCORE>

**Contents:** 40 skills — 28 original, 12 imported with full provenance —
plus 34 shared reference documents, validation tooling and a catalogue of 60
verified upstream sources. A separate `model-lab/` module adds Heretic/model
behaviour tooling.

---

## What it is

- A **project-level skills library**: drop `.opencode/skills/` into a repo and the
  agent discovers each skill by its description.
- **Opinionated where it matters**: server authority, mobile performance budgets,
  data-loss prevention, evidence-based releases.
- **Auditable**: imported skills are byte-identical to upstream, checksummed, and
  licence-cleared. Generated indexes are reproducible.

## What it is not

- Not a collection of installable applications. Large tools are catalogued and
  linked, not bundled.
- Not a guarantee of results. Where numbers are estimates (retention benchmarks,
  performance budgets, revenue scenarios), they are labelled as such.
- Not a home for unlicensed content. If a repository has no licence file, its
  content is not copied.

## Quick start

### OpenCode (project-level)

```bash
git clone https://github.com/gamerytzombie306-alt/DEVCORE.git DEVCORE
cd your-project
mkdir -p .opencode
cp -R ../DEVCORE/.opencode/skills .opencode/skills
```

Restart the session. Skills are advertised by description and loaded on demand.

### OpenCode (global)

```bash
mkdir -p ~/.config/opencode/skills
cp -R DEVCORE/.opencode/skills/* ~/.config/opencode/skills/
```

### Claude Code / other Agent Skills tools

```bash
mkdir -p ~/.claude/skills
cp -R DEVCORE/.opencode/skills/* ~/.claude/skills/
```

Each skill is a directory containing `SKILL.md` with YAML frontmatter, so it can
be copied into any tool that reads the Agent Skills format. Grouping directories
are not used in DEVCORE, so flat discovery always works.

Full instructions, including selective install and removal, are in
[INSTALLATION.md](INSTALLATION.md).

## Using it

Once installed, ask for the outcome, not the skill name:

- “Players duplicate currency by spamming the buy remote — audit this place.”
  → `multiplayer-security-auditor`, `roblox-networking`
- “Our Android build drops to 22 FPS on a 2 GB phone.”
  → `mobile-performance-engineer`
- “Design a progression curve that does not wall at level 20.”
  → `game-economy-balancer`, `game-retention-engineer`
- “Write a launch runbook for a Roblox update next Friday.”
  → `product-launch-engineer`, `release-verifier`
- “Model a stylised character and export it to Roblox with budgets.”
  → `blender-asset-engineer`, `imported: blender-export-pipelines`
- “Review this agent for prompt injection and runaway loops.”
  → `ai-agent-engineer`, `security-auditor`
- “Find competitions I can actually enter this quarter.”
  → `competition-opportunity-researcher`, `competition-strategist`

The agent chooses skills by matching its description. If a skill does not trigger,
say “use the `<skill-id>` skill”.

## Organisation

| Category | Skills | Focus |
| --- | --- | --- |
| Game development | 8 | Roblox engineering, security, retention, economy, thumbnails, competitions, release |
| 3D and creative | 5 | Blender pipeline, characters, worlds, animation, game UI |
| Software engineering | 3 | Architecture, API integration, testing and debugging |
| AI and agents | 2 | Agent engineering and workflows |
| Automation | 1 | CI/CD, cron, webhooks, n8n-style flows |
| Business | 4 | Revenue, launch, growth, opportunity research |
| Security | 2 | Application security, dependencies |
| Quality and release | 2 | QC standards, release verification |
| Meta | 1 | Creating and maintaining skills |
| Imported | 12 | Curated upstream skills, pristine and attributed |

The full, generated list is [SKILL_INDEX.md](SKILL_INDEX.md).

### model-lab module (separate from the 40 skills)

`model-lab/` is a standalone operational module for local open-weight models
and Heretic-style behavior editing (abliteration / arbitrary-rank ablation).
It contains CLI tools (`check_deps.py`, `discover_models.py`,
`prepare_experiment.py`) plus references and templates. It is deliberately not
installed into `.opencode/skills/`.

### V2 documentation

- [V2_ROADMAP.md](V2_ROADMAP.md) — what V2 adds and its domains.
- [SKILL_CATALOG.md](SKILL_CATALOG.md) — skill catalog.
- [SECURITY_SKILLS.md](SECURITY_SKILLS.md), [CREATIVE_SKILLS.md](CREATIVE_SKILLS.md), [VIDEO_PRODUCTION_SKILLS.md](VIDEO_PRODUCTION_SKILLS.md) — planned domains.
- [TEST_REPORT.md](TEST_REPORT.md) — test evidence and blocked items.
- [SOURCE_PROVENANCE.md](SOURCE_PROVENANCE.md), [REJECTED_CANDIDATES.md](sources/rejected-candidates.md) — source decisions.
- [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) — installation.
- [LICENSE_AUDIT.md](LICENSE_AUDIT.md) — licence summary.

## Repository map

```
DEVCORE/
├── .opencode/skills/     # the library: one directory per skill
├── references/           # shared checklists, budgets, schemas, templates
├── templates/            # skill template, release gate, source record
├── scripts/              # validator, link checker, secret scanner, builders
├── sources/              # source-status.csv, import decisions, methodology
├── audits/               # verification records for this repository
├── tests/                # self-tests for the tooling and structure
├── SKILL_INDEX.md        # generated index
├── SOURCE_CATALOG.md     # generated catalogue of 60 sources
├── INSTALLATION.md       # per-agent installation
├── AI_INSTRUCTIONS.md    # how an agent should use this library
├── CONTRIBUTING.md       # how to add or fix a skill
├── SECURITY.md           # reporting and handling
├── LICENSES.md           # licence map
└── CHANGELOG.md
```

## Adding a skill

1. Start from `templates/skill/SKILL.md`.
2. Follow `skill-factory` — its checklist is the acceptance criteria.
3. Validate and index:

```bash
python3 scripts/validate_skills.py
python3 scripts/check_links.py
python3 scripts/scan_secrets.py
python3 scripts/build_index.py
```

A skill is not accepted if it is a placeholder or a summary of generic advice.
See [CONTRIBUTING.md](CONTRIBUTING.md).

## Updating upstream sources

Imported skills are never hand-edited. To update one:

```bash
git clone --depth 1 https://github.com/<owner>/<repo> /tmp/upstream
git -C /tmp/upstream rev-parse --short HEAD
# replace .opencode/skills/<id>/ entirely
# regenerate UPSTREAM.md (checksums + new commit)
python3 scripts/validate_skills.py
```

`sources/source-status.csv` and `SOURCE_CATALOG.md` record the commit and date.
The procedure is detailed in [sources/upstream-repositories.md](sources/upstream-repositories.md).

## Quality and security

- Every skill is validated for frontmatter, ID format, required sections and
  placeholders (`scripts/validate_skills.py`).
- Local links are checked (`scripts/check_links.py`); imported upstream-external
  references are reported and skipped, never patched.
- The repository is scanned for secret patterns (`scripts/scan_secrets.py`).
- Imported content was read before copying: no install hooks, no runtime network
  calls, no embedded instructions that redirect the agent.
- The current audit record is in [audits/](audits/).

## Reporting problems

Open an issue with the skill ID, the agent and version, the prompt used, and what
happened instead. For security issues, follow [SECURITY.md](SECURITY.md).

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md). Small, verifiable improvements are
preferred over new categories. Every change must keep the validators green.

## Licence

Original DEVCORE content is MIT. Imported skills retain their upstream licences;
see [LICENSES.md](LICENSES.md) and `licenses/`.

## Status

| Component | Status |
| --- | --- |
| Original skills (28) | IMPLEMENTED, VALIDATED |
| Imported skills (12) | IMPLEMENTED, provenance verified |
| Documentation and indexes | IMPLEMENTED |
| Validation tooling and self-tests | VALIDATED (see `audits/`) |
| GitHub publication | **PUBLISHED** — <https://github.com/gamerytzombie306-alt/DEVCORE> (public, verified 2026-12-10) |
