# DEVCORE

A curated, extensible AI skills and engineering knowledge library for game
development, software engineering, AI agents, 3D design, automation, business,
marketing, security and creative production.

DEVCORE is built to be loaded by [OpenCode](https://opencode.ai), AntiGem and any
Agent Skills–compatible coding agent. It is not a prompt dump: every original
skill defines triggers, a workflow, expected outputs, a quality checklist, failure
modes and verification requirements.

**Repository:** <https://github.com/gamerytzombie306-alt/DEVCORE>

**Contents (V2):** 167 skills — 65 original, 102 imported with full provenance
from 14 upstream repositories — plus 13 routing modes, a generated skill
dependency graph, 34 shared reference documents, validation tooling and a
catalogue of 69 verified upstream sources. A separate `model-lab/` module adds
local-model behaviour tooling.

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
- “Set up a Wi-Fi audit of my own router.”
  → `authorized-engagement-operator`, `wireless-security-lab`
- “This malware sample is suspicious; analyse it safely.”
  → `malware-analysis-sandbox`, `reverse-engineering-analyst`
- “Cut a 30s trailer from this footage with captions and loudness checks.”
  → `cinematic-trailer-editor`, `ffmpeg-automation-engineer`, `video-qa-specialist`
- “Keep my character consistent across 20 illustrations.”
  → `character-consistency-director`

The agent chooses skills by matching its description. If a skill does not trigger,
say “use the `<skill-id>` skill”.

## Organisation

Routing profiles (see [MODES.md](MODES.md)): SOFTWARE_ENGINEERING,
GAME_DEVELOPMENT, CYBERSECURITY_DEFENSIVE, AUTHORIZED_PENTEST, CTF_LAB,
DIGITAL_FORENSICS, AI_ENGINEERING, BLENDER_3D, ANIMATION_STUDIO, VIDEO_PRODUCTION,
ROBLOX_CINEMATICS, BUSINESS_AND_GROWTH, RESEARCH_AND_ANALYSIS.

| Domain | Original | Imported | Focus |
| --- | --- | --- | --- |
| Game development | 8 | 0 | Roblox engineering, security, retention, economy, thumbnails, competitions |
| 3D and creative | 10 | 31 | Blender, rigging, hair, clothing, mocap, facial, VFX, procedural |
| AI and agents | 10 | 0 | Agents, memory, RAG, MCP, local models, evals, AI security, browser, computer-use |
| Video and motion | 10 | 11 | YouTube, Shorts, trailers, FFmpeg, motion graphics, audio, captions, QA, machinima |
| Security | 12 | 53 | Engagement gate, pentest, defence, IR, forensics, malware, RE, OSINT, threat intel |
| Software engineering | 3 | 0 | Architecture, APIs, testing and debugging |
| Business and marketing | 4 | 3 | Revenue, launch, growth, pricing, PRD, SEO |
| Synthetic media | 4 | 0 | Consistency, provenance, consented likeness, detection |
| Quality and release | 2 | 0 | QC standards, release gate |
| Automation | 1 | 0 | CI/CD, cron, webhooks, idempotency |
| Meta | 1 | 0 | Skill authoring and curation |
| Imported-only families | 0 | 4 | Roblox networking, game feel, debugging, unlock |

The full, generated list is [SKILL_INDEX.md](SKILL_INDEX.md).

### model-lab module (separate from the skills)

`model-lab/` is a standalone operational module for local open-weight models
and Heretic-style behavior editing (abliteration / arbitrary-rank ablation).
It contains CLI tools (`check_deps.py`, `discover_models.py`,
`prepare_experiment.py`) plus references and templates. It is deliberately not
installed into `.opencode/skills/`.

### V2 documentation

- [V2_ROADMAP.md](V2_ROADMAP.md) — what V2 adds and its domains.
- [SKILL_CATALOG.md](SKILL_CATALOG.md) — skills by domain, with entry points.
- [MODES.md](MODES.md), [SKILL_GRAPH.md](SKILL_GRAPH.md) — generated routing and dependency views.
- [SECURITY_SKILLS.md](SECURITY_SKILLS.md), [CREATIVE_SKILLS.md](CREATIVE_SKILLS.md), [VIDEO_PRODUCTION_SKILLS.md](VIDEO_PRODUCTION_SKILLS.md) — domain guides.
- [TEST_REPORT.md](TEST_REPORT.md) — executed, blocked and not-performed tests.
- [SOURCE_PROVENANCE.md](SOURCE_PROVENANCE.md), [REJECTED_CANDIDATES.md](REJECTED_CANDIDATES.md) — source decisions.
- [INSTALLATION.md](INSTALLATION.md), [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) — installation.
- [LICENSE_AUDIT.md](LICENSE_AUDIT.md), [COMPATIBILITY_MATRIX.md](COMPATIBILITY_MATRIX.md) — licences and agent/tool support.

## Repository map

```
DEVCORE/
├── .opencode/skills/     # the library: one directory per skill
├── modes/                # routing profiles (modes.json)
├── references/           # shared checklists, budgets, schemas, templates
├── templates/            # skill template, release gate, source record
├── scripts/              # validators, link checker, secret scanner, builders
├── sources/              # source-status.csv, security review, methodology
├── audits/               # verification records for this repository
├── tests/                # self-tests for the tooling and structure
├── SKILL_INDEX.md        # generated index (167 skills)
├── MODES.md              # generated routing profiles
├── SKILL_GRAPH.md        # generated dependency graph
├── skill-graph.json      # machine-readable graph
├── SOURCE_CATALOG.md     # generated catalogue of 69 sources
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
| Original skills (65) | IMPLEMENTED, VALIDATED |
| Imported skills (102 from 14 upstreams) | IMPLEMENTED, provenance and checksums verified |
| Routing modes (13) and skill graph | IMPLEMENTED, VALIDATED |
| Documentation and indexes | IMPLEMENTED, generated files reproducible |
| Validation tooling and self-tests | VALIDATED — 371 tests passed (see [TEST_REPORT.md](TEST_REPORT.md)) |
| Video workflow execution test | EXECUTED with FFmpeg 9.1 (see TEST_REPORT) |
| Blender / wireless / malware-lab execution | BLOCKED — tools not available in the build environment |
| GitHub publication | **PUBLISHED** - <https://github.com/gamerytzombie306-alt/DEVCORE> · [V2.0.0 release](https://github.com/gamerytzombie306-alt/DEVCORE/releases/tag/v2.0.0) |
