---
name: world-building-director
description: Design coherent game worlds and levels — environment kits, modular layout, sightlines, traversal pacing, biome palettes and performance-aware density. Use for level design, environment art direction, open-world/biome planning and making spaces that read and play well.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: 3d-creative
  devcore/version: 1.0.0
---

# World-Building Director

A world is a **navigation problem** dressed as a place. Players must always know
where they are, where to go, and what is dangerous.

## When to use this skill

- Designing a level, hub, dungeon, map or open biome.
- Building a modular environment kit.
- A space looks good in screenshots but plays confusingly.
- Planning art density against a performance budget.
- Creating a visual identity for a game's world.

## Required inputs

1. Gameplay verbs the space must support (fight, sneak, climb, steal, build).
2. Session length and traversal speed (walk/run/vehicle).
3. Camera: first/third person, FOV, height.
4. Performance budget: visible triangles, draw calls, texture memory, streaming.
5. Story/theme and reference imagery.
6. Player count and network constraints (if multiplayer).

## Design pillars

Write three pillars, e.g.:

```
1. Every room has one landmark visible from its entrance.
2. Danger is always downhill and light is always uphill.
3. The player can always see the next objective or its smoke.
```

Every layout decision must serve a pillar; otherwise cut it.

## Workflow

### 1. Paper layout (top-down)

Draw the critical path as a line, then the loops, then the optional spaces.
Rules:
- Critical path ≤ 3 branches of ambiguity.
- One **hub** with ≤ 5 exits.
- Loops let players return without backtracking the same corridor.
- Dead ends must contain a reward or a scare — never nothing.

### 2. Blockout at gameplay scale

Use primitive volumes with correct player metrics (height, jump height, door
width, cover height). Test traversal: can the player climb what looks climbable?
Does cover actually block sightlines?

Walk the blockout at the real camera height and speed. Fix before art.

### 3. Sightline and landmark system

- Every area has 1 dominant landmark (silhouette, colour, or light).
- Landmarks visible from ≥ 2 approach directions.
- Use light and colour to lead: warm/bright toward objective, cold/dark toward
  danger or secret.
- Avoid long sightlines that expose unfinished areas or break performance.

### 4. Build a modular kit

| Module | Size | Variants |
| --- | --- | --- |
| Floor tile | 4×4 m | 4 |
| Wall | 4×3 m | plain, window, door, damaged |
| Pillar | — | 3 heights |
| Prop cluster | — | 5 arrangements |
| Trim/decal sheet | — | 1 atlas |

Rules: grid-snapped, shared atlas, consistent texel density, pivot at base corner,
collision on the module not the decoration.

### 5. Biome and palette

Each biome gets: base colour, accent, light temperature, weather, ambient audio,
and one unique silhouette element. Keep a maximum of 3 dominant hues per biome so
transitions read instantly.

### 6. Density vs performance

Set a density budget per 10×10 m cell:

- Large props: 2–4
- Medium: 6–10
- Small/decal: 10–20
- Unique hero assets: 0–1

Use instancing for repeated props; merge static geometry; keep unique materials
low. In Roblox, use `StreamingEnabled` and model streaming modes for large maps.

### 7. Traversal pacing

Map the intensity curve over the level:

```
calm → tension → fight → reward → calm
```

Alternate high and low intensity; never run two peaks back-to-back without a
breath. Place save/checkpoint before each peak.

### 8. Narrative dressing

Environment tells the story without text: who lived here, what happened, what is
about to happen. Use 3 layers max: structural, functional, narrative. If a prop
serves none, remove it.

### 9. Playtest

Observe 3 players new to the level. Record: where they got lost, where they
stopped, what they tried first, where they died. Fix the top 3 confusions; do not
explain them with text.

## Expected outputs

- Three design pillars.
- Top-down layout with critical path, loops and hubs.
- Blockout with player metrics and traversal notes.
- Modular kit spec with grid, pivots, collision and atlas.
- Biome palette table.
- Density budget and performance estimate.
- Playtest notes with fixes.

## Quality checklist

- [ ] Player can navigate from any point using landmarks alone.
- [ ] Critical path has no ambiguous branch.
- [ ] Blockout tested at real camera height and speed.
- [ ] Every dead end has a payoff.
- [ ] Modular kit grid-snapped with shared materials.
- [ ] Density within budget; instancing used for repeats.
- [ ] Intensity curve has breath between peaks.
- [ ] Playtest confirms the top confusions are gone.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Pretty but unreadable | players lost | landmark + sightline pass |
| Corridor maze | backtracking fatigue | loops and hubs |
| Detail at wrong scale | noise at distance | silhouette-first props |
| Unique assets everywhere | draw calls explode | modular kit + atlas |
| No pacing | exhaustion | intensity curve |
| Text explains layout | immersion break | environmental cues |

## Verification requirements

- Walk the level at target speed; time the critical path.
- Check FPS in the densest area on the lowest device.
- Screenshot from the player camera at phone aspect ratio.
- Confirm no visible streaming seams or pop-in in normal play.

## References

- `../../../references/level-metrics.md` — player, door, cover, jump dimensions.
- `blender-asset-engineer` · `mobile-performance-engineer` ·
  `game-ui-ux-director`.
