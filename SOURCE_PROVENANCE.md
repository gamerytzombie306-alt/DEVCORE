# SOURCE_PROVENANCE

Registry of every skill imported into DEVCORE. Generated from the
`UPSTREAM.md` inside each imported skill by `scripts/build_provenance.py`.

- Upstream repositories: **14**
- Imported skills: **102**
- Method: byte-identical copy at the recorded commit, SHA-256 checksums
  in `UPSTREAM.md`, verified by `scripts/validate_skills.py`.

| Repository | Skills | Commit | Licence | Imported |
| --- | --- | --- | --- | --- |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | 2 | `57d90c8` | MIT | 2026-12-10 |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | 1 | `b209a09` | MIT | 2026-12-10 |
| [aminghaseminia/blender-animation-skill](https://github.com/aminghaseminia/blender-animation-skill) | 5 | `a49faba` | MIT | 2026-12-10 |
| [briiirussell/cybersecurity-skills](https://github.com/briiirussell/cybersecurity-skills) | 42 | `b198754` | MIT | 2026-12-10 |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | 1 | `e3c5fbb` | MIT | 2026-12-10 |
| [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) | 25 | `6a3a46f` | MIT | 2026-12-10 |
| [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | 2 | `38c4a02` | Apache-2.0 | 2026-12-10 |
| [kekurttel/pentest-skills](https://github.com/kekurttel/pentest-skills) | 7 | `d7a865e` | MIT | 2026-12-10 |
| [murrtada/bug-bounty-agent-skills](https://github.com/murrtada/bug-bounty-agent-skills) | 4 | `0a69db3` | MIT | 2026-12-10 |
| [obra/superpowers](https://github.com/obra/superpowers) | 2 | `22f0b46` | MIT | 2026-12-10 |
| [phuryn/pm-skills](https://github.com/phuryn/pm-skills) | 1 | `9af7bfd` | MIT | 2026-12-10 |
| [promptadvisers/unlock](https://github.com/promptadvisers/unlock) | 1 | `80da901353651f37031cada60ecd5a6acf31237a` | AGPL-3.0-or-later (GNU Affero General Public License v3) | 2026-12-10 |
| [Rwijngaarden/blender_skills](https://github.com/Rwijngaarden/blender_skills) | 3 | `b1b21df` | MIT | 2026-12-10 |
| [VisualxIntelligence/motion-tools-and-skills](https://github.com/VisualxIntelligence/motion-tools-and-skills) | 6 | `70be7dd` | MIT | 2026-12-10 |

## Imported skill ids by repository

### addyosmani/agent-skills

`performance-optimization`, `security-and-hardening`

### AgriciDaniel/claude-seo

`seo-audit`

### aminghaseminia/blender-animation-skill

`manim-animation`, `motion-design`, `motion-studio`, `remotion-motion-graphics`, `video-composition`

### briiirussell/cybersecurity-skills

`agent-supply-chain-audit`, `ai-risk-management`, `api-audit`, `breach-patterns`, `business-logic-testing`, `cicd-security`, `cloud-audit`, `container-audit`, `control-audit`, `crypto-audit`, `csf-mapping`, `dependency-audit`, `disk-forensics`, `finding-triage`, `fuzzing-harness`, `hipaa-audit`, `iam-audit`, `incident-triage`, `log-watch`, `malware-triage`, `mobile-audit`, `native-code-review`, `osint-recon`, `owasp-audit`, `patch-sweep`, `pci-audit`, `personal-opsec`, `privacy-engineering`, `prompt-injection`, `recon`, `red-team-engagement`, `scanner-pipeline`, `secrets-audit`, `security-comms`, `security-start`, `siem-detection`, `soc-operations`, `threat-hunting`, `threat-modeling`, `variant-analysis`, `vuln-research`, `web-pentest`

### coreyhaines31/marketingskills

`pricing`

### EL4CTEO/blender-skills

`blender-addon-development`, `blender-animation`, `blender-asset-qa`, `blender-character-rigging`, `blender-clothing`, `blender-environment-kits`, `blender-facial-shapekeys`, `blender-geometry-nodes`, `blender-hair-grooming`, `blender-hardsurface-modeling`, `blender-lighting-lookdev`, `blender-pbr-materials`, `blender-pipeline-automation`, `blender-rendering`, `blender-retopology-uv`, `blender-scene-setup`, `blender-sculpting`, `blender-simulation`, `blender-stylized-npr`, `blender-texture-baking`, `blender-texturing`, `blender-time-of-day`, `blender-video-editing`, `blender-weather-fx`, `blender-workflow-recipes`

### gamedev-skills/awesome-gamedev-agent-skills

`game-feel`, `roblox-networking`

### kekurttel/pentest-skills

`exploitation`, `osint`, `post-exploitation`, `privilege-escalation`, `reporting`, `web-app`, `wireless`

### murrtada/bug-bounty-agent-skills

`bb-methodology`, `evidence-hygiene`, `hunt-graphql`, `hunt-llm-ai`

### obra/superpowers

`systematic-debugging`, `verification-before-completion`

### phuryn/pm-skills

`create-prd`

### promptadvisers/unlock

`unlock`

### Rwijngaarden/blender_skills

`blender-core`, `blender-export-pipelines`, `blender-game-optimization`

### VisualxIntelligence/motion-tools-and-skills

`beat-sync-editing`, `cinematic-previs`, `diagram-animation`, `motion-art-direction`, `motion-effects`, `shot-composition`

## Rules

1. Imported directories are never edited.
2. An update replaces the whole directory and regenerates `UPSTREAM.md`.
3. `scripts/validate_skills.py` fails on any checksum mismatch.
4. Licences are stored verbatim in `licenses/`.
