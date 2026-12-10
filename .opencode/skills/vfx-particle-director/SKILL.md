---
name: vfx-particle-director
description: Design real-time and rendered VFX - particle systems, shaders, impact FX, trails, destruction and compositing - with performance budgets for mobile. Use for game effects, Blender simulations or cinematic VFX.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: 3d-creative
  devcore/version: 1.0.0
  devcore/modes: [BLENDER_3D, ANIMATION_STUDIO, GAME_DEVELOPMENT]
---

# VFX and Particle Director

An effect exists to **communicate a game event**: hit, heal, danger, pickup, death. If it does not make the event clearer or more satisfying, cut it.

## When to use this skill

- Designing impact, ability, ambient or UI effects.
- Particles tank the frame rate on mobile.
- Blender simulation (smoke, fire, cloth, fluids) for cinematics.
- Compositing rendered VFX onto footage.
- Deciding between shader, particles and animation.

## Required inputs

1. The event and its gameplay meaning.
2. Camera distance(s) and screen coverage.
3. Performance budget (particles alive, overdraw, draw calls).
4. Style: stylised, realistic, anime.
5. Target engine and available shaders.

## Budget first

| Platform | Particles alive | Transparent overdraw | FX draw calls |
| --- | --- | --- | --- |
| Mobile low | 200-400 | ≤ 3 layers | ≤ 15 |
| Mobile mid | 500-1000 | ≤ 5 | ≤ 30 |
| PC | 2k-10k | ≤ 10 | ≤ 80 |

Overdraw is the silent killer: 10 full-screen transparent layers at 1080p is 10x fill cost even with 0 particles.

## Workflow

### 1. Define the read

```
Event: sword hit
Read: impact point, direction, weight, element
Duration: 0.2-0.4s
Silhouette at 50% screen: a sharp flash + sparks radiating along the swing
```

### 2. Layer the effect

```
1. Anticipation (optional): glow, wind-up
2. Impact: flash, core shape, camera shake
3. Debris: sparks, chunks, trails
4. Aftermath: smoke, decal, lingering glow
5. Audio (paired, not an afterthought)
```

Timing: flash 1-3 frames, debris 6-20 frames, smoke 0.5-2s.

### 3. Choose the technique

| Need | Technique | Cost |
| --- | --- | --- |
| Soft glow, sparks | billboard particles | low |
| Precise shape | mesh particles | medium |
| Ground crack | decal / mesh | low |
| Flowing energy | shader / UV scroll | low |
| Destruction | simulation / pre-fractured | high |
| Cinematic smoke/fire | Blender simulation + bake | high (offline) |
| Stylised toon | custom shader, low particle count | low |

Prefer shaders and animated meshes over thousands of particles.

### 4. Build in engine

Roblox: `ParticleEmitter`, `Beam`, `Trail`, `Sparkles`, `Highlight`, `Attachment`.
Use `Enabled` toggling and pooling; never create emitters per hit.
Unity: VFX Graph / Shuriken; Unreal: Niagara. Keep a pooled, data-driven effect.

### 5. Tune values

- Lifetime vs. speed: sparks should travel then fade, not vanish mid-air.
- Size over lifetime: shrink or grow with purpose.
- Colour ramp: hot core → cooler edges.
- Gravity and drag for weight.
- Randomness: 10-20% for organic feel, 0 for mechanical.
- Screen shake: small (1-3 px), short (0.1s), trauma-based.

### 6. Blender simulation for cinematics

```
Domain: gas/fire/smoke, fluid, cloth, rigid body
Resolution: low for preview, high only for final
Bake to disk; never re-simulate on every render
Render with motion blur and a separate pass
```

### 7. Composite

Render passes (beauty, emission, Z, motion vectors) and composite over the plate. Match grain, blur and colour. Add light interaction (an effect should light its surroundings).

### 8. Validate performance

Measure on the lowest device: average frame time with 10 effects on screen, worst case (boss fight), and memory. Cap simultaneous effects and pool them.

## Expected outputs

- Effect spec: event, read, duration, layers.
- Technique choice with cost.
- Implemented effect (engine or Blender).
- Performance measurement on target device.
- Audio pairing notes.

## Quality checklist

- [ ] Effect communicates the event.
- [ ] Readable at gameplay distance.
- [ ] Within particle/overdraw/draw-call budget.
- [ ] Pooled, not instantiated per event.
- [ ] Colour and timing consistent with the style.
- [ ] Paired with audio.
- [ ] No full-screen overdraw stacking.
- [ ] Measured on the lowest device.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Overdraw stacking | mobile FPS collapse | fewer layers, smaller quads |
| Per-hit instantiation | GC spikes | pooling |
| Too long | spammy | 0.2-0.4s for impacts |
| No audio | feels flat | pair sound |
| Effect lights nothing | pasted-on | add light interaction |
| Simulation on every render | slow iteration | bake |

## Verification requirements

- Frame-time capture with the effect on/off.
- Worst-case stress test (10 effects).
- Visual check at phone resolution.

## References

- Imported: `blender-simulation`, `blender-geometry-nodes` (EL4CTEO/blender-skills, MIT).
- `game-feel`, `blender-asset-engineer`, `mobile-performance-engineer`.
