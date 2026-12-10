---
name: cinematic-trailer-editor
description: Cut trailers, teasers and promos - beat structure, music sync, shot selection, title cards, sound design and platform variants. Use for game trailers, film-style promos, Roblox update trailers or pitch videos.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: video
  devcore/version: 1.0.0
  devcore/modes: [VIDEO_PRODUCTION, ROBLOX_CINEMATICS]
---

# Cinematic Trailer Editor

A trailer is a **promise plus escalation**. It sells a feeling, not a feature list.

## When to use this skill

- A game/update trailer is needed.
- Footage exists but the cut feels flat.
- Choosing music and syncing hits.
- Making 30s / 15s / 6s variants from one master.
- Pitch or Kickstarter video.

## Required inputs

1. Goal: announce, hype, explain, pitch.
2. Footage library (gameplay, cinematics, logo).
3. Music track (licensed) or a plan to compose.
4. Title/logo and key text.
5. Target platforms and lengths.

## Structure (30-60s)

```
0-3s    cold open - strongest image, no logo
3-10s   establish world/character
10-25s  escalation - cuts shorten, music builds
25-35s  peak - the biggest moment
35-45s  title card + tagline
45-50s  release date / CTA
```

For 15s: hook → one escalation → title → date.
For 6s bumper: one image + logo.

## Workflow

### 1. Select the music first

The track defines the edit. Choose a licensed track with clear build/drop, or compose. Note the BPM and the hits (kick, snare, drop).

### 2. Beat map

Mark every significant musical hit on the timeline. Cuts land on hits, or deliberately against them for tension.

### 3. Select shots by emotion, not chronology

Make a bin: "awe", "speed", "danger", "funny", "beautiful". Build the emotional arc from the bins, not from the feature order.

### 4. Cut to rhythm

- Start shots on the beat, end before the next.
- Shorten cuts as the track builds (4s → 2s → 1s → 0.5s).
- Let one shot breathe at the peak.
- Use match cuts and whip transitions on beats.

### 5. Title cards

- One idea per card: logo, tagline, date.
- Hold ≥ 1.5s for reading, or use a shorter text.
- Animate text with the music (sync the lockup to a hit).
- Do not stack three cards at the end.

### 6. Sound design

```
music bed + whoosh + impact + riser + sub drop + UI clicks
```
- Impacts on cuts, risers into reveals.
- Dialogue only if it sells the fantasy in one line.
- Mix: music loud, SFX accents, voice clear.

### 7. Grade and finish

Consistent look across shots: match contrast and colour, add vignette/grain if cinematic, keep UI hidden.

### 8. Variants

Master at 16:9, then:
- 9:16 vertical: recrop the subject, bigger text.
- 1:1 for feeds.
- 6s bumper from the best 6 seconds.
- Platform-specific captions.

### 9. QA

- [ ] First frame is strong muted.
- [ ] Every text card readable at 480p.
- [ ] Audio no clipping; loudness target met.
- [ ] Release date correct (the most common error).
- [ ] Assets licensed.
- [ ] Variants match the master's message.

## Expected outputs

- Music choice and beat map.
- Shot bin and assembled edit.
- Title cards and tagline.
- Sound design pass.
- Master + platform variants.
- QA record.

## Quality checklist

- [ ] Hook in the first 3 seconds.
- [ ] Escalation with shortening cuts.
- [ ] Cuts on musical hits.
- [ ] One clear title moment.
- [ ] Correct date and platform names.
- [ ] Audio mixed and normalised.
- [ ] All footage/music licensed.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Feature-list trailer | forgettable | emotion-first, features implied |
| Wrong date | player confusion | triple-check at export |
| Music ignored | flat edit | beat map first |
| Too many title cards | clutter | one logo + one date |
| Spoiling everything | no mystery | hold the best for the peak |

## Verification requirements

- Watch muted, then with sound.
- Check text at phone size.
- Confirm the date and platform from a primary source.
- Confirm licences for footage and music.

## References

- `cinematic-camera-director`, `roblox-machinima-director`,
  `youtube-video-producer`, `audio-design-engineer`.
