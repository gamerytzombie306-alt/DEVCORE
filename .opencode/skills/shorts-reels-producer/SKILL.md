---
name: shorts-reels-producer
description: Produce vertical short-form video for YouTube Shorts, Instagram Reels and TikTok - hook, loop, captions, pacing, safe zones and batch workflows. Use for clips, teasers, devlogs or repurposed long-form content.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: video
  devcore/version: 1.0.0
  devcore/modes: [VIDEO_PRODUCTION]
---

# Shorts and Reels Producer

A short is a **loop with a hook**. 60 seconds is long; most successful shorts are 12-35.

## When to use this skill

- Cutting clips from long-form or gameplay.
- Planning a daily/weekly short cadence.
- A short has views but no retention.
- Repurposing a vertical animation or 3D render.

## Required inputs

1. Source material or original idea.
2. Platform(s): aspect 9:16, length limits, caption style.
3. Audio: voice, music, SFX.
4. Channel style (font, colour, intro length).
5. Batch capacity (how many per week).

## The formula

```
0-2s   hook (visual + text + motion)
2-10s  setup / promise
10-30s payoff
25-35s loop or CTA
```

Looping: the last frame should connect to the first ("wait, watch again").

## Workflow

### 1. Find the moment

For long-form repurposing, find the 20-40 second segment that stands alone: a surprise, a result, a mistake, a before/after. If it needs 60 seconds of context, it is not a short.

### 2. Write the hook

Three hooks per idea, pick one:
- Result first: show the finished thing, then explain.
- Tension: "this broke my game".
- Number: "3 things I got wrong".
- Question the viewer can answer.

### 3. Cut for pace

- Cut every 1-3 seconds (or on every sentence).
- Remove all pauses and "um".
- Zoom/pan to vary the frame.
- Keep the subject in the middle 80% (safe area for UI).

### 4. Captions

- Big, bold, high contrast, 2-4 words per line.
- Positioned above the platform's UI (bottom ~20% reserved).
- Same font and colour every time (identity).
- Fix auto-captions; they are often wrong on jargon.

### 5. Audio

- Voice intelligible over music.
- Trending audio is optional and ages fast; use your own for evergreen.
- Hit sounds on cuts.
- Loudness normalised to the platform's target.

### 6. Export presets

| Platform | Resolution | FPS | Bitrate | Length |
| --- | --- | --- | --- | --- |
| Shorts | 1080x1920 | 30/60 | 8-12 Mbps | ≤ 60s (≤ 3min now) |
| Reels | 1080x1920 | 30 | 8-12 Mbps | ≤ 90s |
| TikTok | 1080x1920 | 30/60 | 8-12 Mbps | ≤ 10min |

```bash
ffmpeg -i in.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" \
  -c:v libx264 -b:v 10M -c:a aac -b:a 192k out.mp4
```

### 7. Batch production

```
Monday: choose 5 ideas, write 5 hooks
Tuesday: record/edit all
Wednesday: captions, QA, schedule
```

Consistency beats perfection. One good short daily beats one great short monthly.

### 8. QA

- [ ] Hook visible in the first frame.
- [ ] Text inside safe area.
- [ ] Captions accurate.
- [ ] Audio not clipped.
- [ ] Loop point smooth.
- [ ] No personal data / API keys.
- [ ] Music licensed.

## Expected outputs

- 3 hook options per short.
- Edited 9:16 master.
- Caption file and styled captions.
- Platform presets exported.
- Posting schedule and metadata.

## Quality checklist

- [ ] Hook in ≤ 2 seconds.
- [ ] Pace: cut every 1-3s.
- [ ] Captions fixed and styled.
- [ ] Safe zones respected.
- [ ] Loop designed.
- [ ] Licensed audio.
- [ ] Exported per platform.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Slow intro | swipe-away | start at the payoff |
| Wall of text | unreadable | 2-4 words per line |
| Caption in UI zone | hidden | safe area |
| No loop | flat ending | connect to first frame |
| Repurposed without a hook | no views | re-cut for standalone |

## Verification requirements

- Watch on a phone, not a monitor.
- Check the first frame and last frame.
- Confirm caption sync by ear on 3 random points.

## References

- `youtube-video-producer`, `subtitle-voiceover-producer`, `video-qa-specialist`,
  `motion-graphics-designer`.
