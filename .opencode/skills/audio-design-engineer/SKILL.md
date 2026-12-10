---
name: audio-design-engineer
description: Design and mix game/video audio - SFX layering, ambience, music integration, dialogue, loudness and implementation - with a headphone and phone-speaker check. Use for trailers, gameplay, cutscenes or Roblox sound design.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: video
  devcore/version: 1.0.0
  devcore/modes: [VIDEO_PRODUCTION, GAME_DEVELOPMENT]
---

# Audio Design Engineer

Audio is **half the experience and the first thing players notice is missing**. Design it with the visual, not after.

## When to use this skill

- Trailers, cutscenes, gameplay SFX.
- Roblox sound design (`Sound`, `SoundGroup`, rolloff).
- Mixing dialogue + music + effects.
- Loudness normalisation for platforms.
- Creating placeholder-proof sound direction.

## Required inputs

1. Picture lock or near-lock (audio to picture).
2. Dialogue/voice tracks.
3. Music track(s) with licence.
4. Reference sound design (2-3 examples and why).
5. Target platform and playback context (phone speaker, headphones, TV).

## Mix targets

| Element | Level | Notes |
| --- | --- | --- |
| Dialogue | -6 to -3 dBFS peak | intelligibility first |
| Music | -18 to -24 dB under voice | duck under speech |
| SFX | -12 to -6 dB peaks | accents |
| Ambience | -30 dB | continuous bed |
| Master | -14 LUFS (web), -16 (podcast), -23 (broadcast) | true peak ≤ -1 dBTP |

## Workflow

### 1. Spot the picture

Mark where sound is needed: impacts, transitions, off-screen space, silence.

```
00:03 whoosh -> cut
00:07 impact + sub drop on logo
00:12 ambience in
```

Silence is a tool: drop everything before a big hit.

### 2. Layer SFX

A convincing sound is 2-4 layers:

```
hit = transient (click) + body (thud) + tail (reverb) + sub (30-60Hz)
whoosh = noise sweep + pitch envelope + stereo movement
UI = short sine/triangle blip + soft click
```

Pitch-shift and randomise slightly between repeats so it does not sound robotic.

### 3. Ambience and space

- Bed of 2-3 loops (wind, crowd, machine hum).
- Reverb matching the space: small room short, cave long.
- Duck ambience under dialogue.

### 4. Music

- Cut music at story beats, not just fades.
- Stinger on reveals.
- Duck with sidechain or volume automation under voice.
- Loop seamlessly if it is game music.

### 5. Dialogue

- Clean: noise reduction, de-ess, EQ cut low rumble.
- Compress gently, normalise each line to the same loudness.
- Sync check: lip-sync within 1-2 frames.

### 6. Roblox specifics

```
SoundGroup hierarchy:
  Master (volume 0.8)
    Music (0.5)
    SFX (0.8)
    Voice (1.0)
    Ambience (0.4)

Sound properties: RollOffMode (InverseTapered), RollOffMinDistance,
RollOffMaxDistance, PlaybackSpeed, Looped, SoundId.
```
- Preload with `ContentProvider:PreloadAsync`.
- Pool sounds; do not clone per hit.
- Set `SoundService.AmbientReverb` per zone.
- Respect a mute/volume setting and persist it.

### 7. Export and normalise

```bash
ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k mix.m4a
```

Keep a master WAV (48 kHz, 24-bit) and a platform encode.

### 8. Check everywhere

- Headphones: detail, stereo, harshness.
- Phone speaker: does the dialogue survive? (Almost always the real test.)
- Low volume: does the mix still read?
- Mono: no phase cancellation.

## Expected outputs

- Sound map to picture.
- SFX layers and source list with licences.
- Mix session or documented chain.
- Platform encodes.
- Playback test notes.

## Quality checklist

- [ ] Dialogue intelligible on a phone speaker.
- [ ] Music ducked under voice.
- [ ] Loudness normalised.
- [ ] No clipping (true peak ≤ -1 dBTP).
- [ ] Loops seamless.
- [ ] All assets licensed.
- [ ] Mono-compatible.
- [ ] Mute setting works.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Music too loud | dialogue lost | duck/sidechain |
| Thin SFX | weak impact | layer + sub |
| Clipping | distortion | limiter, gain staging |
| Headphones-only mix | dead on phone | phone speaker test |
| Unlicensed music | takedowns | licensed or original |

## Verification requirements

- Phone speaker and headphone pass.
- Loudness meter check.
- Mono compatibility check.
- Confirm licences for every asset.

## References

- `youtube-video-producer`, `cinematic-trailer-editor`, `game-feel`,
  `roblox-master-engineer`.
