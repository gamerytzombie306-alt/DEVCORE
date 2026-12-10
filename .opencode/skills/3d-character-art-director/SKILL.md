---
name: 3d-character-art-director
description: Direct stylised 3D character art from brief to engine-ready avatar — proportions, silhouette, colour scripting, modular clothing, rig-ready topology, face/shape keys and avatar identity. Use for hero characters, Roblox avatars (R15/custom), UGC concepts and character style guides.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: 3d-creative
  devcore/version: 1.0.0
---

# 3D Character Art Director

Characters are the most reused asset in a game. Decide the **identity system**
before modelling a single vertex.

## When to use this skill

- Designing a hero/player character or a cast with shared identity.
- Building a Roblox avatar with custom proportions and clothing.
- Making a character read at gameplay distance (and 64 px on a phone).
- Creating a style guide others can model against.
- Auditing existing characters for inconsistency.

## Required inputs

1. Game fantasy and character role (player, NPC, boss, mascot).
2. Camera distance(s) and typical screen size on target devices.
3. Art direction references: 3–5 images with notes on *why* they work.
4. Technical limits: joints, bones, texture size, modular slots.
5. Story/identity constraints: culture, age, class, faction.

## Identity system (build this first)

Write a **character bible** with 5 rules that every character obeys:

1. **Shape language**: e.g. players = round, enemies = angular, bosses = spiked.
2. **Proportion**: head/body ratio, limb length, exaggeration axis.
3. **Palette**: 1 primary, 1 secondary, 1 accent, 1 neutral; per-faction palettes.
4. **Detail density**: number of distinct shapes allowed on screen at gameplay zoom.
5. **Signature**: one identifiable element (mask, scarf, glow, crest).

If a character breaks a rule, it must break it for a story reason, documented.

## Workflow

### 1. Silhouette first

Draw/block 6–10 silhouettes in solid black at 1 inch tall. Keep the 3 most
distinct. Test: can you name each one from shape alone? If two read the same,
differentiate the proportion axis (height, shoulder width, head size).

### 2. Thumbnail the read

At gameplay distance the character occupies ~2–4% of the screen. Block colour
masses: what 3 shapes remain? Those are the design. Details smaller than 1% of
the character's screen height are invisible — remove or exaggerate them.

### 3. Proportion and rig planning

| Style | Head | Torso | Limbs |
| --- | --- | --- | --- |
| Stylised hero | 1/4.5 body | broad | 3-segment |
| Chibi | 1/2.5 | short | 2-segment |
| Realistic-ish | 1/7.5 | natural | 3-segment |

Before modelling, confirm: joint positions, bend direction, twist bones, and
whether clothing is skinned or rigid-parented. Retopology must follow the rig,
not the other way around.

### 4. Topology for deformation

- Edge loops around shoulders, elbows, hips, knees.
- No poles on high-deformation surfaces.
- Keep quads on the body; triangles only in hidden/rigid areas.
- Mouth/eye area: geometry sufficient for expression shape keys if needed.
- Target counts: mobile hero 15–30k tris, NPC 3–8k, background 1–3k.

### 5. Materials and colour scripting

- Use a limited palette; value contrast carries the read.
- Assign colour by role, not by mood: faction colour on the torso, role accent on
  shoulders/head.
- Texture: one atlas for body, one for clothing if modular.
- Emissive only for gameplay-relevant signals (weak point, rarity).

### 6. Modularity

If the game sells/earns cosmetics, design slots:

```
head | hair | face | torso | arms | legs | back | waist | feet
```

Every slot must: hide the body underneath, share the same skeleton, and not clip
at the extremes of the animation set. Test all slots against 3 extreme poses.

### 7. Face and expression

- Stylised faces: eyes and mouth carry 90% of expression; keep them large and
  high-contrast.
- Shape keys: minimum `blink`, `smile`, `angry`, `hurt`; visemes only if voiced.
- Roblox: use `Face` texture or dynamic head only if the pipeline supports it;
  document the choice.

### 8. Engine verification

Import, then check: scale, rig, weights at joints, material slots, shadow, LOD,
and the character at actual gameplay camera distance on a phone aspect ratio.

## Expected outputs

- A character bible (5 rules) and faction palettes.
- 3 approved silhouettes and one refined design sheet (front/side/back).
- Topology screenshots with loop placement noted.
- Material/texture set with atlas layout.
- Modular slot map with clipping test results.
- Engine screenshots at gameplay distance.

## Quality checklist

- [ ] Silhouette identifies the character at 1 inch.
- [ ] Palette limited and role-coded.
- [ ] Topology supports the full animation set without collapse.
- [ ] Triangle/texture budgets met.
- [ ] Every cosmetic slot tested against extreme poses.
- [ ] Face reads at 64 px.
- [ ] Scale and pivot correct in engine.
- [ ] Style guide written so another artist can match it.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Detail overload | mush at distance | 3-mass read, exaggerate |
| Inconsistent proportions | cast looks unrelated | character bible |
| Rig-unfriendly topology | shoulder collapse | loops before rigging |
| Palette drift | characters blend together | faction palette table |
| Clipping cosmetics | broken silhouettes | slot testing matrix |
| Realistic face on stylised body | uncanny | match stylisation level |

## Verification requirements

- Render at gameplay camera and phone aspect ratio; compare to the design sheet.
- Animate 3 extreme poses; check deformation visually.
- Confirm engine scale against a reference human.
- Confirm all materials compile on the lowest target device.

## References

- `../../../references/character-bible-template.md`
- `blender-asset-engineer` · `animation-pipeline-engineer` ·
  `game-ui-ux-director`.
- Imported: `blender-game-optimization`, `blender-export-pipelines`.
