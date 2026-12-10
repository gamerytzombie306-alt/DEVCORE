# V2_ROADMAP

DEVCORE V2 - Maximum Capability Expansion.
Status: **IMPLEMENTED and VALIDATED** on 2026-12-10 (a few creative executions are
BLOCKED by missing desktop tools; see TEST_REPORT.md).

## What V2 preserves from V1

- All 28 V1 original skills, unchanged.
- All 12 V1 imported skills with `UPSTREAM.md` provenance, commit SHAs and SHA-256 checksums.
- All licence texts and attribution.
- The 34 shared references, templates, scripts and source catalogues.
- V1 is tagged (`v0.1.0`, `v1.0.0`) and kept on `main`/`v1-stable`.
- `v2-pre-expansion` marks the tree before this expansion.

## What V2 adds

| Area | Delivered |
| --- | --- |
| Skills | 167 total: 65 original, 102 imported (was 40) |
| Security research | 10 new originals + 53 imported security skills |
| AI engineering | 7 new originals (RAG, MCP, local models, evals, browser, computer-use, memory) |
| 3D and animation | 5 new originals + 31 imported Blender/animation skills |
| Video production | 10 new originals + 11 imported motion/video skills |
| Synthetic media | 4 new originals (consistency, provenance, consent, detection) |
| Architecture | `modes/modes.json` + generated `MODES.md`, `skill-graph.json` + `SKILL_GRAPH.md`, security-review metadata, provenance and licence registries |
| Tooling | `build_modes.py`, `build_graph.py`, `build_provenance.py`, extended validator and `check_all.sh` |
| Docs | this roadmap, SKILL_CATALOG, SECURITY_SKILLS, CREATIVE_SKILLS, VIDEO_PRODUCTION_SKILLS, SOURCE_PROVENANCE, LICENSE_AUDIT, COMPATIBILITY_MATRIX, TEST_REPORT, REJECTED_CANDIDATES, INSTALLATION_GUIDE, CHANGELOG |

## Domains

| Domain | Focus | Authorization posture |
| --- | --- | --- |
| Cybersecurity and security research | Authorized testing, defence, forensics, malware analysis, RE, OSINT, threat intel, IR, AI security, CTF | Fail-closed: `authorized-engagement-operator` gate |
| Advanced AI engineering | Agents, multi-agent, RAG, MCP, local models, evals, browser/computer-use, memory | Sandbox and least privilege |
| 3D, animation and cinematic | Blender modelling to rendering, rigging, mocap, facial, VFX, procedural | Standard creative tooling |
| Video production | YouTube, Shorts/Reels, trailers, motion graphics, audio, captions, FFmpeg, QA, machinima | Standard |
| Original character and synthetic media | Consistency, provenance (C2PA), consented likeness, detection | Consent-only, non-sexual, labelled |

## Operational modes

13 routing profiles in `modes/modes.json`:

SOFTWARE_ENGINEERING, GAME_DEVELOPMENT, CYBERSECURITY_DEFENSIVE,
AUTHORIZED_PENTEST, CTF_LAB, DIGITAL_FORENSICS, AI_ENGINEERING, BLENDER_3D,
ANIMATION_STUDIO, VIDEO_PRODUCTION, ROBLOX_CINEMATICS, BUSINESS_AND_GROWTH,
RESEARCH_AND_ANALYSIS.

## Explicit exclusions

Recorded so the boundary is auditable, not implied:

- Sexual or explicit synthetic media (including hentai/porn generation), sexual
  deepfakes and impersonation. Refused.
- Likeness or voice cloning without documented consent.
- Offensive action against systems without authorization.
- Malware, credential stealers, hidden telemetry.
- Unlicensed or licence-ambiguous upstream content.

## Remaining work (not blockers for V2)

1. Launch each supported agent and record skill discovery (blocked: no agent CLI here).
2. Run a Blender render and a full NLE edit (blocked: no Blender/NLE here).
3. Import more `openai/skills` with per-skill notices if a gap appears.
4. Add mode-aware installer (`scripts/install_mode.sh`).
5. Grow the eval suite for skill trigger quality.
6. Re-check upstream sources monthly; update imports by full directory replacement.
