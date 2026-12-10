---
name: roblox-machinima-director
description: Plan and produce Roblox machinima - script, staging, avatar casting, camera capture, Studio recording and post-production in a game engine. Use for Roblox cinematics, skits, trailers or story videos.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: video
  devcore/version: 1.0.0
  devcore/modes: [ROBLOX_CINEMATICS, VIDEO_PRODUCTION]
  devcore/requires: [roblox-master-engineer]
---

# Roblox Machinima Director

Machinima is **film-making with a game as the set**. The engine gives you free assets and terrible camera control; plan around that.

## When to use this skill

- A Roblox cinematic, skit or story video.
- A game trailer shot inside Roblox.
- Avatar-based animation with limited rigs.
- Needing consistent characters across shots.

## Required inputs

1. Script or beat sheet.
2. Cast: avatars (with permission for likeness of real people; use original characters by default).
3. Sets: Roblox places or built environments.
4. Camera plan.
5. Recording method: Studio, in-game, or replay capture.
6. Music and voice assets with licences.

## Workflow

### 1. Script and shot list

```
SCENE 2 - THE VAULT
SHOT 2.1  WIDE   vault door, two guards
SHOT 2.2  MEDIUM guard A looks at the alarm
SHOT 2.3  INSERT hand on keypad
SHOT 2.4  CLOSE guard B turns
```

Keep shots short (2-5 s). Roblox animation is limited; cut around what you cannot do.

### 2. Cast avatars

- Use original characters or your own avatars.
- If a real person's likeness/avatar is used, get written permission.
- Keep each character's outfit and accessories consistent (save the avatar config).
- Classic blocky avatars are easier to animate than complex layered clothing.

### 3. Build or choose sets
- Use your own place or one licensed for the purpose.
- Remove clutter that breaks the composition; hide unneeded parts from the camera.
- Set `Lighting` intentionally: `ClockTime`, `Atmosphere`, `Bloom` off/on for style.
- Avoid other players: use a private server / Studio.

### 4. Animate

- Use `Animator:LoadAnimation` with custom animations (Moon Animator or Studio).
- Key poses rather than full performances: anticipate, action, settle.
- For dialogue, use camera cuts + emotes rather than lip-sync.
- Test in Studio with `Play` and a scripted camera.

### 5. Camera

```lua
-- scriptable camera in Studio
local cam = workspace.CurrentCamera
cam.CameraType = Enum.CameraType.Scriptable
cam.CFrame = CFrame.lookAt(Vector3.new(0, 8, 12), Vector3.new(0, 3, 0))
-- animate with TweenService for moves
```
- Prefer smooth tweened moves over shaky handheld (unless intentional).
- Lock the camera per shot; record each shot separately.
- Use `FieldOfView` for drama, not to hide geometry problems.

### 6. Record

Options:
- Studio `Record` button / screenshot sequence.
- In-game screen recording with a private server.
- `ViewportFrame` render capture for clean shots.
- Third-party capture tools on the same machine (respect the rules).

Record at the highest resolution and fps the machine allows, with no UI (`hide UI`), and keep a slate (shot number) at the start of each take.

### 7. Edit

```
select takes -> assemble per shot list -> rough cut -> timing -> VFX/titles -> sound -> grade -> export
```

Match the style: Roblox footage is low-poly; lean into it with stylised titles and sound.

### 8. Sound and voice

- Voice: record separately, act with energy.
- Lip-sync is optional; camera cuts cover it.
- Add UI/game SFX.

### 9. QA

- Consistent outfits, no floating accessories, no other players in frame.
- No UI elements (chat, leaderboard) unless intended.
- Aspect ratio and safe areas.
- Credits for music and collaborators.

## Expected outputs

- Script and shot list.
- Avatar/set bibles.
- Recorded takes with slates.
- Edited master and platform variants.
- Credits and licence list.

## Quality checklist

- [ ] Shots planned before recording.
- [ ] Avatars consistent across shots.
- [ ] Real-likeness permission documented.
- [ ] Private server/Studio, no bystanders.
- [ ] Camera scripted and smooth.
- [ ] Audio clean.
- [ ] Credits complete.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Improvised camera | unusable footage | scripted camera per shot |
| Random players in frame | ruined takes | private server |
| Inconsistent outfits | continuity errors | avatar bible |
| Long unbroken shots | boring | cut every 2-5s |
| Using someone's avatar without consent | ethical/legal issue | permission |

## Verification requirements

- Watch each shot for continuity.
- Confirm no UI or bystanders.
- Confirm permissions for likeness/avatars.
- Confirm music licences.

## References

- `roblox-master-engineer`, `cinematic-camera-director`,
  `animation-pipeline-engineer`, `video-qa-specialist`.
