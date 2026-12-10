# SKILL_GRAPH

Dependency graph generated from skill frontmatter by `scripts/build_graph.py`.
Machine-readable: `skill-graph.json`.

- Skills: **167** (imported 102)
- Explicit `requires` edges: **4**
- Modes: **13**

## Requires edges

| Skill | Requires |
| --- | --- |
| `ai-app-security-tester` | `authorized-engagement-operator` |
| `browser-automation-engineer` | `authorized-engagement-operator` |
| `roblox-machinima-director` | `roblox-master-engineer` |
| `wireless-security-lab` | `authorized-engagement-operator` |

## Skill counts per mode

| Mode | Skills |
| --- | --- |
| SOFTWARE_ENGINEERING | 12 |
| GAME_DEVELOPMENT | 12 |
| CYBERSECURITY_DEFENSIVE | 21 |
| AUTHORIZED_PENTEST | 21 |
| CTF_LAB | 13 |
| DIGITAL_FORENSICS | 10 |
| AI_ENGINEERING | 12 |
| BLENDER_3D | 19 |
| ANIMATION_STUDIO | 15 |
| VIDEO_PRODUCTION | 20 |
| ROBLOX_CINEMATICS | 9 |
| BUSINESS_AND_GROWTH | 10 |
| RESEARCH_AND_ANALYSIS | 6 |

## Leaves and hubs

Imported skills carry no DEVCORE metadata and are graph leaves. Modes are
the routing layer; `requires` is the correctness layer (e.g. an offensive
skill requires the authorization gate).
