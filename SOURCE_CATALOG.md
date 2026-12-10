# SOURCE_CATALOG

Every source consulted for DEVCORE, with licence, maintenance signal,
import decision and the reason. Generated from `sources/source-status.csv`
by `scripts/build_catalog.py`.

- Sources verified: **69** (2026-12-10)
- Repositories imported from: **14**
- Sources catalogued but not imported: **53**
- Sources rejected: **2**

Verification method: repository page HTTP status, default-branch commit
date from the public commits Atom feed, licence text fetched from the
repository root. Star counts are approximate (shields.io) and are a
secondary signal only.

## Imported

| Repository | Licence | Skills imported | Last commit | Risk notes |
| --- | --- | --- | --- | --- |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | MIT | seo-audit | 2026-12-01 | MIT; per-skill LICENSE.txt present; no executables. |
| [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) | MIT | 25 skills | 2026-12-07 | MIT; bpy scripts only run inside Blender. install/ scripts not imported. |
| [Rwijngaarden/blender_skills](https://github.com/Rwijngaarden/blender_skills) | MIT | blender-core blender-game-optimization blender-export-pipelines | 2026-11-13 | MIT; imported skills ship small bpy helper scripts (not executed by DEVCORE). |
| [VisualxIntelligence/motion-tools-and-skills](https://github.com/VisualxIntelligence/motion-tools-and-skills) | MIT | 6 skills | 2026-12-10 | MIT; 100 MB repo with heavy assets; only 6 small guide dirs imported. |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | MIT | security-and-hardening performance-optimization | 2026-12-03 | MIT; reference-heavy, no executables. |
| [aminghaseminia/blender-animation-skill](https://github.com/aminghaseminia/blender-animation-skill) | MIT | 5 skills | 2026-11-11 | MIT; requires Blender/Remotion/FFmpeg to execute (not installed here). |
| [briiirussell/cybersecurity-skills](https://github.com/briiirussell/cybersecurity-skills) | MIT | 42 skills | 2026-11-18 | MIT; scripts only in examples/target (deliberately vulnerable demo app - never deploy). |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | MIT | pricing | 2026-12-09 | MIT; includes evals.json and references; no executables. |
| [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | Apache-2.0 | roblox-networking game-feel | 2026-12-07 | Apache-2.0; includes executable references only as docs; no install scripts in imported skills. |
| [kekurttel/pentest-skills](https://github.com/kekurttel/pentest-skills) | MIT | 7 skills | 2026-08-03 | MIT; upstream install.sh uses curl\|bash and was NOT imported or executed. Offensive payload examples for labs. |
| [murrtada/bug-bounty-agent-skills](https://github.com/murrtada/bug-bounty-agent-skills) | MIT | 4 skills | 2026-09-27 | MIT; install.sh not imported. 3 skills rejected for missing frontmatter (bb-report, bb-verify, bb-handoff). |
| [obra/superpowers](https://github.com/obra/superpowers) | MIT | systematic-debugging verification-before-completion | 2026-11-03 | MIT; includes shell helpers for debugging; not executed by DEVCORE. |
| [phuryn/pm-skills](https://github.com/phuryn/pm-skills) | MIT | create-prd | 2026-11-08 | MIT; single SKILL.md, no dependencies. |
| [promptadvisers/unlock](https://github.com/promptadvisers/unlock) | AGPL-3.0 | unlock | 2026-11-18 | AGPL-3.0 copyleft; keep LICENSE + attribution. Scripts edit local models via Heretic; no install hooks, no network calls beyond git clone of Heretic during setup. |

## Rejected

| Repository | Licence | Reason |
| --- | --- | --- |
| [stabilityai/TripoSR](https://github.com/stabilityai/TripoSR) | moved | 404 at original path; project moved to VAST-AI-Research/TripoSR (MIT). |
| [hyperframes/hyperframes](https://github.com/hyperframes/hyperframes) | none | No licence, low activity, could not verify project identity. Rejected. |

## Game development and Roblox

| Repository | Licence | Last commit | Format | Why catalogued, not imported |
| --- | --- | --- | --- | --- |
| [Donchitos/Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) | MIT | 2026-11-09 | Claude commands/agents (not SKILL.md) | Command-based, not portable as skills without conversion. |
| [JohnnyMorganz/StyLua](https://github.com/JohnnyMorganz/StyLua) | AGPL-3.0 | 2026-10-11 | CLI tool | AGPL tool; invoke as an external binary. |
| [Kampfkarren/selene](https://github.com/Kampfkarren/selene) | AGPL-3.0 | 2026-11-30 | CLI tool | AGPL tool; invoke as an external binary. |
| [mulosbron/game-dev-skills](https://github.com/mulosbron/game-dev-skills) | none | 2026-12-07 | Agent Skills | No licence file; do not redistribute. |
| [rojo-rbx/rojo](https://github.com/rojo-rbx/rojo) | AGPL-3.0 | 2026-12-09 | CLI tool | AGPL: do not bundle into a networked service without compliance review. |

## 3D, Blender and generative 3D

| Repository | Licence | Last commit | Format | Why catalogued, not imported |
| --- | --- | --- | --- | --- |
| [blender/blender](https://github.com/blender/blender) | GPL-2.0 | 2026-12-10 | Application | GPL application; tool dependency only, not bundled. |
| [cnr-isti-vclab/PyMeshLab](https://github.com/cnr-isti-vclab/PyMeshLab) | GPL-3.0 | 2026-02-03 | Python/C++ library | GPL: linking into proprietary code is a licence problem. |
| [donmccurdy/glTF-Transform](https://github.com/donmccurdy/glTF-Transform) | MIT | 2026-12-10 | various |  |
| [gumyr/build123d](https://github.com/gumyr/build123d) | Apache-2.0 | 2026-12-10 | various |  |
| [microsoft/TRELLIS](https://github.com/microsoft/TRELLIS) | MIT | 2026-10-27 | various |  |
| [mrdoob/three.js](https://github.com/mrdoob/three.js) | MIT | 2026-12-10 | various |  |
| [Stability-AI/stable-fast-3d](https://github.com/Stability-AI/stable-fast-3d) | Stability AI Community License | 2025-01-22 | Python model repo | Non-OSI community licence with use restrictions; no redistribution. |
| [Tencent-Hunyuan/Hunyuan3D-2](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) | Tencent Hunyuan 3D 2.0 Community Licence | 2025-10-28 | Python model repo | Territorial restrictions (not EU/UK) and commercial limits. |
| [VAST-AI-Research/TripoSR](https://github.com/VAST-AI-Research/TripoSR) | MIT |  | Python model repo | Moved from stabilityai/TripoSR. Verified at new URL. |
| [zeux/meshoptimizer](https://github.com/zeux/meshoptimizer) | MIT | 2026-12-08 | various |  |

## UI/UX and visual design

| Repository | Licence | Last commit | Format | Why catalogued, not imported |
| --- | --- | --- | --- | --- |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT | 2026-12-09 | Agent Skills | SKILL.md files contain a brand-specific canned first response; not imported to avoid injecting marketing copy. |
| [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills) | Apache-2.0 | 2026-12-05 | Agent Skills | Requires Google Stitch service/credentials for most skills. |
| [ibelick/ui-skills](https://github.com/ibelick/ui-skills) | MIT | 2026-12-07 | Docs site, not SKILL.md | No SKILL.md format; would need conversion. |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | MIT | 2026-12-10 | Agent Skills + CLI | Large; overlaps DEVCORE UI skills. Candidate for future import. |
| [nutlope/hallmark](https://github.com/nutlope/hallmark) | MIT | 2026-11-11 | Agent Skills | Single design skill; overlaps UI skills. |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Apache-2.0 | 2026-12-10 | Agent Skills (multi-agent) | 119 MB repo with duplicated skill trees across agent directories. |

## AI agent skills and instructions

| Repository | Licence | Last commit | Format | Why catalogued, not imported |
| --- | --- | --- | --- | --- |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | MIT | 2026-11-20 | Agent Skills | 984 skills; high duplication risk. Catalogued for reference. |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | MIT | 2026-12-03 | Agent Skills | 480 skills; overlaps many categories. |
| [anthropics/skills](https://github.com/anthropics/skills) | none (no licence file) | 2026-12-04 | Agent Skills + spec | No licence file: all rights reserved; do not redistribute. Links only. |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | Apache-2.0 (stated in README) | 2026-07-24 | Agent Skills (mixed) | No LICENSE file; 864 skills largely mirrors of third-party content with varying terms. |
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | MIT | 2026-12-10 | Instructions/prompts/agents | Format differs from Agent Skills; conversion needed. |
| [openai/skills](https://github.com/openai/skills) | Apache-2.0 (per skill) | 2026-06-24 | Agent Skills | Per-skill LICENSE.txt; repo root has none. Importable one skill at a time with attribution. |
| [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills) | MIT | 2026-12-10 | Agent Skills | Shallow clone failed (size/time); metadata verified via repository page. |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | MIT (stated in README) | 2026-11-20 | Agent Skills | No LICENSE file; MIT claimed only in README. Treat redistribution as ambiguous. |
| [wshobson/agents](https://github.com/wshobson/agents) | MIT | 2026-12-08 | Claude agents | Agent definitions, not skills. |

## Automation and agent orchestration

| Repository | Licence | Last commit | Format | Why catalogued, not imported |
| --- | --- | --- | --- | --- |
| [activepieces/activepieces](https://github.com/activepieces/activepieces) | MIT | 2026-12-10 | various |  |
| [All-Hands-AI/OpenHands](https://github.com/All-Hands-AI/OpenHands) | MIT | 2026-12-10 | various |  |
| [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) | MIT | 2026-12-10 | various |  |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | MIT | 2026-12-10 | various |  |
| [langgenius/dify](https://github.com/langgenius/dify) | Apache-2.0 | 2026-12-10 | various |  |
| [microsoft/autogen](https://github.com/microsoft/autogen) | CC-BY-4.0 | 2026-11-12 | Python framework | Documentation-style licence; verify before redistribution. |
| [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | Apache-2.0 | 2026-12-05 | various |  |
| [n8n-io/n8n](https://github.com/n8n-io/n8n) | Sustainable Use License (fair-code) | 2026-12-10 | Node automation platform | Not OSI-approved; resale restricted. |

## Business, marketing and product

| Repository | Licence | Last commit | Format | Why catalogued, not imported |
| --- | --- | --- | --- | --- |
| [career-ops-hq/career-ops](https://github.com/career-ops-hq/career-ops) | MIT | 2026-12-08 | Agent Skills | Shallow clone failed (timeout); metadata verified via repository page. |
| [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) | MIT | 2026-12-10 | Agent Skills | Requires network/API access at runtime. |

## Video, motion and creative tooling

| Repository | Licence | Last commit | Format | Why catalogued, not imported |
| --- | --- | --- | --- | --- |
| [clonn/awesome-agent-video-skills](https://github.com/clonn/awesome-agent-video-skills) | MIT | 2026-10-10 | experiments + scripts (no SKILL.md) | No SKILL.md files; not loadable as skills without conversion. |
| [comfyanonymous/ComfyUI](https://github.com/comfyanonymous/ComfyUI) | GPL-3.0 | 2026-12-10 | Application | GPL application; run as a service, do not bundle. |
| [FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg) | LGPL-2.1+ (GPL parts optional) | 2026-12-10 | CLI/media library | --enable-gpl changes the whole build to GPL. |
| [processing/p5.js](https://github.com/processing/p5.js) | LGPL-2.1 | 2026-12-09 | JS creative coding library | LGPL file is license.txt (lowercase), not LICENSE. |
| [remotion-dev/remotion](https://github.com/remotion-dev/remotion) | Remotion custom licence | 2026-12-09 | React video framework | Company licence required above a revenue/employee threshold. |

## Security and testing

| Repository | Licence | Last commit | Format | Why catalogued, not imported |
| --- | --- | --- | --- | --- |
| [aquasecurity/trivy](https://github.com/aquasecurity/trivy) | Apache-2.0 | 2026-12-09 | various |  |
| [gitleaks/gitleaks](https://github.com/gitleaks/gitleaks) | MIT | 2026-10-23 | various |  |
| [hardw00t/ai-security-arsenal](https://github.com/hardw00t/ai-security-arsenal) | none | 2026-04-19 | Agent Skills (SKILL.md + scripts) | No licence file: all rights reserved. Setup scripts download external tools. Not imported. |
| [juice-shop/juice-shop](https://github.com/juice-shop/juice-shop) | MIT | 2026-12-08 | various |  |
| [microsoft/playwright](https://github.com/microsoft/playwright) | Apache-2.0 | 2026-12-10 | various |  |
| [pytest-dev/pytest](https://github.com/pytest-dev/pytest) | MIT | 2026-12-09 | various |  |
| [semgrep/semgrep](https://github.com/semgrep/semgrep) | GPL-2.0 | 2026-12-09 | CLI scanner | Community edition is GPL; rules may carry separate terms. |
| [vitest-dev/vitest](https://github.com/vitest-dev/vitest) | MIT | 2026-12-10 | various |  |

## Maintenance

1. Re-check each imported repository monthly (`git ls-remote` + commits feed).
2. Update an import by replacing the whole directory, then regenerate
   `UPSTREAM.md` checksums and run `python3 scripts/validate_skills.py`.
3. Move expired or archived sources to `decision: REJECTED` with a reason;
   never delete the row.

## Notes on licences

- No repository was imported without a permissive licence file at the
  repository root (MIT or Apache-2.0).
- Repositories that only *claim* a licence in a README, or have none, are
  catalogued and linked, never copied.
- GPL/AGPL projects are treated as tools to invoke, not code to bundle.
- Non-OSI model licences (Stability, Tencent Hunyuan) are catalogued only.
