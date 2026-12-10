---
name: blender-asset-engineer
description: Produce game-ready assets in Blender — modelling, retopology, UVs, PBR materials, baking, rigging basics, LODs and export to Roblox/Unity/Unreal/glTF with verified scale and budgets. Use for asset creation pipelines, clean exports, and fixing broken imports.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: 3d-creative
  devcore/version: 1.0.0
---

# Blender Asset Engineer

A game asset is finished when it **imports correctly, hits budget, and looks right
in-engine** — not when it looks good in the viewport.

## When to use this skill

- Creating props, weapons, environment kits or modular pieces.
- Cleaning up a downloaded asset for game use.
- Fixing scale, normals, shading or material issues after import.
- Setting up an export preset that must be repeatable.
- Building an asset QA step into a pipeline.

## Required inputs

1. Target engine and its import rules (Roblox `MeshPart`, Unity FBX, Unreal, glTF).
2. Asset budget: triangles, materials, texture size, bones, collision.
3. Art direction: style, palette, texel density, reference sheet.
4. Unit/scale standard (1 Blender unit = 1 m; Roblox studs conversion).
5. Delivery format and naming convention.

## Conventions that prevent most bugs

- **Apply scale** (`Ctrl+A → Scale`) before UV/export; non-uniform scale breaks
  normals and physics.
- **Origin at the base/pivot** used by the engine (feet for characters, base for
  props).
- **+Y up in glTF, −Y forward**; Blender exports handle axis conversion — verify in
  engine, do not guess.
- **One object per logical asset**; join only when materials are shared.
- **Naming**: `SM_`, `SK_`, `M_`, `T_`, `MI_` prefixes; no spaces, no version
  suffixes like `final_v3`.
- **Transforms clean**: rotation 0, scale 1, location 0 (except intentional pivots).

## Workflow

### 1. Blockout and scale check

Build with primitives at real-world scale next to a human reference (1.8 m).
Verify dimensions against the design doc. Fix scale now — it is expensive later.

### 2. Model

- Hard surface: support loops before subdivision; avoid n-gons on curved surfaces.
- Organic: sculpt → retopo, do not ship a decimated sculpt as a hero asset.
- Keep the silhouette readable; add detail with normal maps, not geometry.

### 3. UV and texel density

- Unwrap with seams on hidden/less visible edges.
- Pack UVs to ~70–80% efficiency.
- Target texel density by screen size: props 512 px/m, hero 1024 px/m.
- UDIM only if the engine supports it; Roblox does not.

### 4. Materials and baking

- One material per asset where possible (fewer draw calls).
- PBR: base colour, roughness, metallic, normal, AO (optional).
- Bake high→low for normals/AO; verify no seams, no flipped greens.
- Textures: power-of-two, correct colour space (base colour sRGB, data linear).

### 5. Collision and LODs

- Collision: simple convex proxies, not the render mesh. Name per engine
  (`UCX_` Unreal, `_collision` Roblox conventions).
- LODs: 100% / 50% / 25% / 10% triangles; silhouette preserved at LOD1.
- Roblox: `RenderFidelity` and `CollisionFidelity` set on import.

### 6. Export

| Target | Format | Notes |
| --- | --- | --- |
| Roblox | FBX (or glTF via importer) | apply transforms, 1 stud = 0.28 m if scaling |
| Unity | FBX | bake axis conversion, no animation unless needed |
| Unreal | FBX | smoothing groups, tangents, `UCX_` collision |
| Web/three.js | glTF/GLB | +Y up, Draco/meshopt optional |
| 3D print | STL/3MF | manifold mesh, mm units |

Export checklist:
- [ ] Only selected objects exported.
- [ ] Modifiers applied or export setting includes them.
- [ ] Tangents exported if normal maps used.
- [ ] No hidden objects, cameras or lights in the export selection.
- [ ] File named per convention.

### 7. Verify in engine

Import into a test scene, then check: scale, orientation, material assignment,
normal map direction, collision, shadow casting, LOD switching, and a screenshot
at gameplay camera distance.

### 8. Automate

Keep a Python script per pipeline for: cleanup, LOD generation, stats, export.
Record versions. Never rely on manual menu steps for a repeated task.

## Expected outputs

- `.blend` source with clean transforms and named collections.
- Exported asset in the target format.
- Textures with correct colour space and size.
- Budget report: triangles, materials, texture memory, bones.
- Engine verification screenshots.
- A repeatable export command/script.

## Quality checklist

- [ ] Transforms applied; scale correct in engine.
- [ ] Normals consistent, no inverted faces.
- [ ] UVs packed, no overlapping shells (unless intentional tiling).
- [ ] Triangle/material/texture budgets met.
- [ ] Collision is simple and matches shape.
- [ ] LODs present and silhouette-safe.
- [ ] Naming convention followed.
- [ ] Verified in the target engine, not just Blender.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Unapplied scale | wrong size, broken normals | apply scale before export |
| Flipped normals | black/invisible in engine | recalculate outside |
| One material per part | hundreds of draw calls | atlas/merge |
| 4K textures on props | memory bloat | size by screen area |
| Complex collision | physics cost, snagging | convex proxies |
| Missing tangents | normal map artifacts | export tangents |

## Verification requirements

- Import into a clean project; no leftover cache.
- Confirm triangle count with the engine's stats, not Blender's.
- Confirm texture memory after compression.
- Confirm the asset renders correctly under the game's lighting.

## References

- Imported: `blender-core`, `blender-game-optimization`, `blender-export-pipelines`,
  `blender-asset-qa` (upstream, not imported — see SOURCE_CATALOG).
- `../../../references/asset-budget-matrix.md`
- `3d-character-art-director` · `animation-pipeline-engineer`.
