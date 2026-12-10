---
name: animation-pipeline-engineer
description: Build game animation pipelines — rig standards, animation clips, root motion, state machines, blending, retargeting, import settings and performance. Use for character animation setup, locomotion/combat animation problems, Roblox R15/custom rigs, or standardising clips across a team.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: 3d-creative
  devcore/version: 1.0.0
---

# Animation Pipeline Engineer

Animation bugs are usually **pipeline bugs**: wrong frame rate, wrong root, wrong
retarget, wrong blend. Fix the pipeline before animating more content.

## When to use this skill

- Setting up locomotion/combat animation for a character.
- Clips look correct in Blender but broken in engine.
- Feet slide, weapons detach, root motion doubles or cancels.
- Standardising animation across multiple characters/rigs.
- Planning an animation state machine and its transitions.

## Required inputs

1. Skeleton/rig spec: bone names, hierarchy, rest pose, units, up-axis.
2. Engine and version (Roblox, Unity, Unreal, Godot, three.js).
3. Animation list with priorities and loops.
4. Frame rate and clip length standards.
5. Gameplay speeds (walk/run) and any root-motion policy.

## Standards to fix up front

- **Frame rate**: 30 fps for stylised, 60 for responsive combat. Export at the
  clip's authored rate; do not resample blindly.
- **Rest pose**: T-pose or A-pose, documented; all characters share it.
- **Root motion**: decide once. Either root motion drives locomotion, or code does
  and the root bone stays at origin. Mixing both causes sliding and doubling.
- **Units**: 1 unit = 1 m; bone lengths consistent across rigs.
- **Naming**: `locomotion_idle`, `locomotion_walk`, `combat_attack_01` — lowercase,
  underscore-separated, no spaces, no version numbers.
- **Orientation**: forward = −Y in glTF, +X in Unreal (per engine), documented.

## Workflow

### 1. Audit the rig

```
[ ] Single root at origin
[ ] Bone names match the engine convention
[ ] No non-uniform scale on bones
[ ] Bind pose matches the mesh
[ ] Weights normalised (1.0 per vertex, max 4 influences mobile)
[ ] Twist bones only if the engine supports them
[ ] Facial bones/shape keys documented
```

Roblox R15: 15 body parts, `Motor6D` joints, `Humanoid` drives locomotion. Custom
rigs must still provide a `Humanoid`-compatible root and `Animator` for replication.

### 2. Author clips to a template

Each clip gets metadata:

```yaml
name: combat_attack_01
fps: 30
frames: 0-24
loop: false
root_motion: none
events: [frame 6 "hitbox_on", frame 12 "hitbox_off", frame 20 "cancel_window"]
```

Events matter more than the curves: gameplay reads events, not visuals.

### 3. Build the state machine

Minimum locomotion set:

```
idle ⇄ walk ⇄ run
  ↘ jump_start → jump_air → land
  ↘ hurt → recover
```

Combat set layered on top (upper-body mask if supported). Rules:

- Transitions have a duration and an interrupt policy.
- Every state has an exit condition (input, timer, event).
- No state can deadlock; add a timeout fallback.
- Blend trees only where continuous (speed 0→1).

### 4. Retargeting

- Match bone names or use a mapping table; never guess.
- Verify hip height and foot contact after retarget.
- Check scale: a 1.8 m rig retargeted to a 1.2 m character must adjust stride, not
  just scale the skeleton.
- Test the extremes: idle, run, crouch, attack.

### 5. Import settings

**Unity**: Humanoid rig for characters, avatar definition, loop time, root
transform rotation/position baked per policy, compression per platform.
**Unreal**: import animations, set root motion mode, enable root motion in the
montage, compression with error tolerance.
**Roblox**: `Animation` asset id per clip, `AnimationTrack` weights, `Priority`
(Action > Movement > Idle), `Looped` flag, `Speed` scaling.
**glTF**: one clip per animation, named exactly as the state machine expects.

### 6. Foot sliding and feel

- Match locomotion speed to stride length: `speed = stride_distance / cycle_time`.
- Add foot IK only if the engine supports it and the budget allows.
- Blend by speed, not by input magnitude alone.
- Add 2–4 frame anticipation on attacks; 3–6 frame recovery, cancellable.

### 7. Performance

- Keyframe reduction: remove redundant keys, keep tangents.
- Mobile: 30 fps clips, max 4 bone influences, no physics-driven bones.
- Roblox: limit simultaneously playing tracks; stop unused tracks.
- Memory: total animation data per character should stay under a few hundred KB.

### 8. Verify

- Capture side-by-side: Blender viewport vs engine.
- Test on the lowest device; check CPU cost of the animator.
- Test all transitions at least 20 times; look for pops and T-pose flashes.
- Test network replication (Roblox) with high latency.

## Expected outputs

- A rig audit with pass/fail per item.
- Clip list with metadata, events and loop flags.
- State machine diagram with transition rules and interrupt policies.
- Import settings per engine.
- Foot-slide calculation and tuning values.
- Verification captures.

## Quality checklist

- [ ] Rig matches engine convention; single root at origin.
- [ ] Root-motion policy consistent across all clips.
- [ ] Every clip has events for gameplay timing.
- [ ] State machine has no deadlocks and a timeout fallback.
- [ ] Retarget verified at extremes.
- [ ] Foot slide < 5% of stride at target speeds.
- [ ] Mobile influence/fps budgets respected.
- [ ] No T-pose flash on any transition.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Mixed root motion | sliding/doubling | single policy |
| Frame-rate mismatch | fast/slow clips | author and export at same fps |
| Bad retarget | floating feet | mapping + hip height |
| Missing events | hits feel late | event-driven timing |
| Too many influences | mobile cost | limit to 4 |
| Transition without blend | pop | blend duration + interrupt rules |

## Verification requirements

- Record a video of every transition, reviewed frame by frame.
- Confirm events fire at the intended frames in-engine.
- Confirm animation CPU cost within budget on device.
- Confirm replication looks correct with simulated 200 ms latency.

## References

- `../../../references/animation-state-machine.md`
- Imported: `blender-core`, `blender-export-pipelines`.
- `3d-character-art-director` · `mobile-performance-engineer`.
