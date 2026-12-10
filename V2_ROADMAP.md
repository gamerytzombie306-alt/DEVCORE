# V2_ROADMAP

DEVCORE V2 — Maximum Capability Expansion
Status: IN PROGRESS (unlock skill installed from its official GitHub repo; model-lab module added; domains A-D pending)

## What V2 preserves from V1
- All 28 original skills (roblox-master-engineer, game-retention-engineer, release-verifier, etc.)
- All 12 imported skills with `UPSTREAM.md` provenance and SHA-256 checksums
- All licences, attribution, commit SHAs
- The 34 shared references, templates, scripts, sources catalogues
- V1 tagged and preserved (`v0.1.0` on `main`)

## New domains to build

| Domain | Focus | Authorization posture |
| --- | --- | --- |
| Cybersecurity & security research | Authorized testing only; skill-gated by scope checks | Fail-closed; user must confirm authorization |
| Advanced AI engineering | Agent architecture, MCP, RAG, evals, local models | Standard; no unsafe model weights |
| 3D, animation & cinematic production | Blender pipeline, rigging, VFX, rendering, export | Standard; creative tooling only |
| Video production | FFmpeg/Remotion workflows, YouTube/Shorts/Reels, QA | Standard |
| Original character & synthetic media | Consistency, provenance, detection | Consensual/non-sexual only; explicit refusal for non-consensual likeness |

## Operational modes (routing profiles)

SOFTWARE_ENGINEERING, GAME_DEVELOPMENT, CYBERSECURITY_DEFENSIVE, AUTHORIZED_PENTEST,
CTF_LAB, DIGITAL_FORENSICS, AI_ENGINEERING, BLENDER_3D, ANIMATION_STUDIO,
VIDEO_PRODUCTION, ROBLOX_CINEMATICS, BUSINESS_AND_GROWTH, RESEARCH_AND_ANALYSIS

The agent selects only the necessary skills per mode; lazy-loaded references keep context small.

## Architecture pillars

- Core orchestration (skill discovery + routing)
- Domain skill groups
- Lazy-loaded references
- Tool prerequisites + compatibility metadata
- Licence registry + provenance registry
- Skill dependency graph
- Security review metadata
- Automated skill validator (extends V1)
- Integration test suite

## Completed in this pass

- `model-lab/` standalone module (discovery, environment check, experiment
  preparation) — separate from the 40 skills.
- `model-lab/references/`, `model-lab/scripts/`, `model-lab/templates/`.
- `sources/heretic-research.json` (Heretic research record).
- V2 docs: SKILL_CATALOG.md, TEST_REPORT.md, SECURITY_SKILLS.md,
  CREATIVE_SKILLS.md, VIDEO_PRODUCTION_SKILLS.md, SOURCE_PROVENANCE.md,
  INSTALLATION_GUIDE.md.
- `sigma-core/` draft standalone package (MIT) with its own checks.

## Blocked items (require hardware or the user's machine)

- /unlock end-to-end model edit — the skill is installed, but this environment has
  no GPU, 1.0 GB free disk (recipe needs ~24.5 GB) and no `uv`; see TEST_REPORT.md.
- Heretic end-to-end run outside /unlock — no PyTorch/GPU/heretic CLI in this environment.
- Blender animation/video render — Blender not installed.
- Model ablation for Qwen — model file not present; downloads require explicit user approval.

## V2 deliverables

- V2_ROADMAP.md
- SKILL_CATALOG.md
- SECURITY_SKILLS.md
- CREATIVE_SKILLS.md
- VIDEO_PRODUCTION_SKILLS.md
- SOURCE_PROVENANCE.md
- LICENSE_AUDIT.md
- COMPATIBILITY_MATRIX.md
- TEST_REPORT.md
- sources/rejected-candidates.md
- INSTALLATION_GUIDE.md
- CHANGELOG.md
- DEVCORE_V2_COMPLETE.zip
- GitHub tag `v2.0.0` + release (if authenticated access is available)

## Success standard (not maximized count)

Real capability, high-quality instructions, working scripts, compatibility, reliable
execution, clear provenance, security, reproducible results.

## Rejected-candidate register

Maintained at `sources/rejected-candidates.md` with URL, reason, and check date.

## Test evidence

Each V2 skill tested for: discovery, loading, workflow execution, missing-dependency
handling, invalid-license handling, authorization checks, conflicting instructions,
duplicate detection, tool availability, OpenCode compatibility, cross-domain workflows,
artifact generation. Statuses: automated / manually verified / blocked / not performed.
