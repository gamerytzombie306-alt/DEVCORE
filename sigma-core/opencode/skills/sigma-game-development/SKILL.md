---
name: sigma-game-development
description: Game architecture, asset pipelines, Roblox/Unity/Unreal/Godot workflows, animation, economy, retention, multiplayer security, thumbnail/icon design.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Game Development

Use for any game development task: architecture, asset creation, scripting, economy design, retention analysis, multiplayer security, store assets, launch preparation. Leverages DEVCORE's 13 game-specific skills.

## When to use this skill

- Designing a game system (combat, progression, economy)
- Creating assets (Blender → engine pipeline)
- Roblox/Luau development (server-authoritative, DataStore, remotes)
- Unity/Unreal/Godot workflows
- Animation rigs, state machines, retargeting
- Retention/economy balancing
- Multiplayer exploit hardening
- Thumbnail/icon/CTR optimization
- Competition/jam submissions
- Pre-launch verification

Do not use it for general software engineering that isn't game-specific.

## Prerequisites

- SIGMA runtime
- DEVCORE skills installed (roblox-master-engineer, game-economy-balancer, etc.)
- Target engine/environment (Roblox Studio, Unity, Unreal, Godot, Blender)
- Optional: Blender for asset creation

## Workflow

### 1. Define the Game Scope

```
Game: <name>
Genre: <genre>
Platform: Roblox / Unity / Unreal / Godot / Web / Mobile
Target: <audience>
Core loop: <one sentence>
Monetisation: <cosmetics / passes / ads / none>
```

### 2. Architecture (Use `roblox-master-engineer` / `software-architect`)

- **Server-authoritative** design (Roblox) or **network model** (other engines)
- **Data flow**: client → server → database → replication
- **Module boundaries**: systems, services, controllers
- **RemoteEvent/RemoteFunction contracts** with validation
- **DataStore schema** with versioning and migration

### 3. Asset Pipeline (Use `blender-asset-engineer`, `blender-export-pipelines`, `blender-game-optimization`)

```
Blender → [modelling, retopology, UVs, PBR, rigging]
       → Export (FBX/glTF/GLB) → Engine import
       → LODs, collision, optimization
```

**Budgets per platform:**
| Platform | Tris/char | Materials | Textures | Bones |
|----------|-----------|-----------|----------|-------|
| Mobile (low) | 5-10K | 1-2 | 512px | 30 |
| Mobile (high) | 15-30K | 3-5 | 1024px | 60 |
| Roblox | 10-20K | 2-4 | 1024px | 60 (R15) |
| PC/Console | 50-100K+ | 10+ | 2048px+ | 100+ |

### 4. Animation (Use `animation-pipeline-engineer`)

- Rig standard (R15, Humanoid, custom)
- Clip naming convention
- Root motion vs in-place
- State machine design
- Blending, layering, IK
- Retargeting workflow

### 5. Economy & Retention (Use `game-economy-balancer`, `game-retention-engineer`)

**Economy:**
- Sources (earn rates) vs Sinks (spend rates)
- Currency curves (soft/hard)
- Inflation control (daily caps, diminishing returns)
- Progression pacing (time to unlock)

**Retention:**
- D1/D7/D30 targets
- Onboarding funnel (tutorial → first win → first social)
- Daily loop (login reward → core activity → progression)
- Comeback mechanics (offline progress, streaks)

### 6. Multiplayer Security (Use `multiplayer-security-auditor`, `roblox-networking`)

- **Never trust the client.** Server validates everything.
- **Rate limits** on all remotes (per-player, per-minute)
- **Hit validation** (server-side raycast, lag compensation)
- **Anti-duplication** (transactional DataStore, idempotency keys)
- **Stat sanitization** (clamp, verify, log anomalies)
- **Replay/logging** for investigation

### 7. Store Assets (Use `game-thumbnail-director`)

- **Icon:** 512x512, readable at 64x64, shows core mechanic
- **Thumbnail:** 1920x1080, single readable hook, no UI clutter
- **CTR testing:** A/B variants, measure, iterate
- **Video trailer:** 15-30s, hook in first 3s, gameplay > cinematic

### 8. Launch Preparation (Use `release-verifier`, `product-launch-engineer`)

- Soft launch → metrics → iterate → global launch
- Device matrix tested
- Save compatibility verified
- Exploit smoke test passed
- Store metadata complete
- Rollback plan ready

### 9. Post-Launch (Use `game-retention-engineer`, `marketing-and-growth-strategist`)

- Cohort analysis weekly
- LiveOps calendar (events, updates)
- Community feedback loop
- Performance monitoring
- A/B test monetisation changes

## DEVCORE Skills Map

| Task | Primary Skill | Supporting |
|------|---------------|------------|
| Roblox architecture | roblox-master-engineer | roblox-networking, roblox-datastores |
| Exploit hardening | multiplayer-security-auditor | roblox-networking |
| Economy design | game-economy-balancer | pricing |
| Retention | game-retention-engineer | marketing-and-growth-strategist |
| Blender assets | blender-asset-engineer | blender-export-pipelines, blender-game-optimization |
| Animation | animation-pipeline-engineer | 3d-character-art-director |
| Thumbnails | game-thumbnail-director | viral-game-researcher |
| Competitions | competition-strategist | competition-opportunity-researcher |
| Launch | release-verifier | product-launch-engineer |
| UI/UX | game-ui-ux-director | mobile-performance-engineer |

## Rules

- **Server authority is non-negotiable** for multiplayer.
- **Asset budgets are hard limits.** Profile before shipping.
- **Economy changes need data.** No "feels right" pricing.
- **Retention is measured in cohorts.** Not DAU alone.
- **Thumbnails must not lie.** Bait-and-switch kills long-term retention.

## Verification

- Architecture documented with data flow diagram
- Asset budgets measured and within limits
- Economy model simulated (spreadsheet or script)
- Retention funnel instrumented
- Security audit passed (no critical/high)
- Store assets A/B tested or reviewed
- Launch checklist complete with evidence

## Integration with SIGMA Runtime

The orchestrator assigns game tasks to specialist roles. For a full game project:

```bash
sigma plan "Build a Roblox tower defense game with cosmetics shop" --executor model
sigma run "Build a Roblox tower defense game with cosmetics shop" --executor model
```

This creates a pipeline: research → architecture → implementation (roblox-master-engineer) → testing → review → security → documentation.