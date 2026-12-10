# CREATIVE_SKILLS

3D, animation and character work in DEVCORE V2. Tool execution (Blender, FFmpeg)
is a prerequisite, and is declared per skill.

## Original creative skills

| Skill | Domain |
| --- | --- |
| `blender-asset-engineer` | Game-ready assets, UVs, PBR, LODs, export |
| `3d-character-art-director` | Character identity, silhouette, topology, modularity |
| `world-building-director` | Level layout, modular kits, sightlines, density |
| `animation-pipeline-engineer` | Rigs, clips, root motion, state machines, retarget |
| `game-ui-ux-director` | HUD, touch layout, menus, accessibility |
| `motion-capture-pipeline` | Mocap cleanup, retarget, foot contact, export |
| `facial-animation-director` | Shape keys, visemes, lip-sync, expression |
| `cinematic-camera-director` | Shot language, lenses, moves, previs |
| `vfx-particle-director` | Particles, shaders, impact FX, budgets |
| `procedural-generation-engineer` | Seeded generation, validation, WFC/noise |
| `animation-pipeline-engineer` | See above |
| `anime-style-animation-director` | Non-explicit stylised 2D/3D timing and impact |
| `character-consistency-director` | Reference packs, continuity across assets |
| `motion-graphics-designer` | Kinetic type, logo reveals, data animation |

## Imported 3D and animation families

| Family | Source | Skills |
| --- | --- | --- |
| Blender deep-dive (MIT) | EL4CTEO/blender-skills | 25: modelling, rigging, clothing, hair, facial shape keys, PBR, texturing, baking, sculpting, retopo/UV, geometry nodes, environment kits, lighting, rendering, simulation, NPR, time-of-day, weather, video editing, addon development, pipeline automation, asset QA, scene setup, workflow recipes, animation |
| Blender foundation (MIT) | Rwijngaarden/blender_skills | `blender-core`, `blender-game-optimization`, `blender-export-pipelines` |
| Animation and motion (MIT) | aminghaseminia/blender-animation-skill | `blender-animation` (not imported to avoid an ID clash), `manim-animation`, `motion-design`, `motion-studio`, `remotion-motion-graphics`, `video-composition` |
| Shot and motion design (MIT) | VisualxIntelligence/motion-tools-and-skills | `cinematic-previs`, `shot-composition`, `motion-art-direction`, `beat-sync-editing`, `diagram-animation`, `motion-effects` |

## Tool prerequisites

| Skill family | Requires |
| --- | --- |
| Blender skills | Blender 3.6+/5.x (bpy scripts run inside Blender) |
| Motion/video skills | FFmpeg, Node 18+ for Remotion, Python for Manim |
| Mocap | Blender or Unity/Unreal retarget tools |
| Facial | Blender shape keys, engine morph targets |

Nothing in the repository installs these tools. `INSTALLATION_GUIDE.md` lists
them with official links.

## Budgets

Reuse the shared references:

- `references/asset-budget-matrix.md` - triangles, materials, textures, bones, LODs.
- `references/animation-state-machine.md` - states, events, foot slide.
- `references/character-bible-template.md` - identity rules.
- `references/level-metrics.md` - traversal and architecture metrics.
- `references/mobile-performance-budget.md` - device budgets.

## What is deliberately not here

- Sexual or explicit character content, including hentai generation. See
  `consented-likeness-workflow` for the boundary and alternatives.
- Likeness or voice cloning without signed consent.
- Content that removes provenance from another creator's work.
