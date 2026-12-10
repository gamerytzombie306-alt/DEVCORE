---
name: youtube-video-producer
description: Produce long-form YouTube videos end to end - concept, hook, script, shot plan, edit, thumbnail, title, description, chapters and publishing QA. Use for tutorials, devlogs, reviews, essays or documentary-style videos.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: video
  devcore/version: 1.0.0
  devcore/modes: [VIDEO_PRODUCTION]
---

# YouTube Video Producer

A long-form video is a **retention curve with content attached**. The first 30 seconds decide the next 10 minutes.

## When to use this skill

- Planning or scripting a YouTube video.
- A video has good content but poor retention.
- Packaging (title + thumbnail) is undecided before production.
- Needing a repeatable production checklist.

## Required inputs

1. Topic, audience, and the promise of the video.
2. Format: tutorial, devlog, review, essay, documentary.
3. Length target and production capacity.
4. Existing channel identity (tone, fonts, intro style).
5. Footage/assets available or to be created.

## Workflow

### 1. Package before producing

Write 3 title + thumbnail pairs first. Pick one. If you cannot make the promise interesting, the video will not be.

```
Promise: "I rebuilt my Roblox game server in one weekend"
Thumbnail: before/after split, big number, face
Title: "I Rebuilt My Roblox Server in 48 Hours"
```

### 2. Outline with retention in mind

```
0:00 hook - the promise + a visual proof
0:20 context - why this matters, what you will see
1:00 section 1 - payoff every 30-60s
...
ending - the result + the next question
```

Every 30-60 seconds: a new visual, a twist, a concrete result, or a question answered.

### 3. Script

- Write for speech: short sentences, contractions.
- One idea per paragraph.
- Say the number, show the number.
- Cut "in this video we will" - just do it.

### 4. Shot plan and assets

| Section | Visual | Audio |
| --- | --- | --- |
| Hook | result footage | voice + music |
| Explainer | screen capture + zoom | voice |
| Demo | gameplay, B-roll | SFX |
| Recap | chart/checklist | music |

Record more B-roll than you think you need.

### 5. Record

- Audio first: quiet room, mic 15-20 cm, limiter; bad audio kills good video.
- Screen capture at 1080p60 if possible; hide notifications.
- Read the script naturally, then cut.

### 6. Edit

```
assembly -> rough cut -> tighten -> B-roll -> graphics -> sound -> colour -> export
```

Rules: cut dead air, cut the first 5 seconds you thought were the hook, zoom to guide attention, captions for key numbers.

### 7. Sound and music

- Voice at -6 to -3 dBFS peak, music at -18 to -24 dB under voice.
- Duck music under speech.
- SFX on transitions and reveals, sparse.

### 8. Package

- Title ≤ 60 chars, front-load the keyword.
- Thumbnail: one subject, 3 words max, contrast.
- Description: 1-line summary, links, chapters.
- Chapters from the outline timestamps.
- End screen: one next video, not five.

### 9. QA before upload

- [ ] Audio levels and no clipping.
- [ ] Captions correct (auto captions fixed).
- [ ] No personal data, keys, or private notifications on screen.
- [ ] Copyright: music and footage licensed.
- [ ] Thumbnail readable at 160px.
- [ ] Title/description accurate, no clickbait mismatch.
- [ ] Chapters start at 0:00.

### 10. Publish and learn

Publish, then after 48h and 7 days read: CTR, average view duration, retention graph. Fix the biggest drop in the next video, not this one.

## Expected outputs

- Chosen title + thumbnail concept.
- Outline with retention beats.
- Script.
- Shot plan.
- Edit decision list.
- Package copy (title, description, chapters, tags).
- QA checklist result.

## Quality checklist

- [ ] Promise clear in the first 10 seconds.
- [ ] Payoff every 30-60s.
- [ ] Audio clean and levelled.
- [ ] Thumbnail and title match the content.
- [ ] Captions correct.
- [ ] No unlicensed assets.
- [ ] No private data on screen.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Producing before packaging | weak hook | title/thumb first |
| Intro too long | early drop-off | hook at 0:00 |
| Monotone visuals | retention sag | B-roll/graphics every 30s |
| Bad audio | low watch time | fix mic/room first |
| Clickbait mismatch | poor satisfaction | honest promise |

## Verification requirements

- Watch the final export once at 1x and once at 2x.
- Check the retention graph after 48h against the outline.
- Confirm all music/footage licences.

## References

- Imported: `video-composition`, `motion-design` (aminghaseminia/blender-animation-skill, MIT).
- `shorts-reels-producer`, `subtitle-voiceover-producer`, `video-qa-specialist`.
