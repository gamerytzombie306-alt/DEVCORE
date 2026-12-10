---
name: video-qa-specialist
description: Validate video deliverables before delivery - technical specs, playback, captions, loudness, color, content safety and platform compliance. Use before uploading a trailer, short, tutorial or client deliverable.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: video
  devcore/version: 1.0.0
  devcore/modes: [VIDEO_PRODUCTION]
  devcore/tool_requires: [ffmpeg, ffprobe]
---

# Video QA Specialist

The last 10 minutes of QA save the re-upload. **Every deliverable is checked against a written spec.**

## When to use this skill

- Before publishing any video.
- After a client revision.
- Before a competition or trailer submission.
- When a video "works on my machine" but fails elsewhere.

## Required inputs

1. The deliverable file(s).
2. The spec: resolution, fps, codec, duration, loudness, captions, platform.
3. Platform upload rules.
4. Content checklist (no keys, no PII, no unlicensed assets).

## Workflow

### 1. Technical probe

```bash
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels \
  -show_entries format=duration,size,bit_rate -of json final.mp4
```

| Check | Expected |
| --- | --- |
| Resolution | matches spec (e.g. 1920x1080) |
| FPS | constant, matches spec (no VFR surprise) |
| Video codec | h264/h265 per platform |
| Pixel format | yuv420p for compatibility |
| Audio | AAC, 48 kHz, stereo |
| Duration | within 1 frame of the edit |
| Faststart | `+faststart` for web |

### 2. Decode integrity

```bash
ffmpeg -v error -i final.mp4 -f null -    # must print nothing
```

Any decoder error = re-export.

### 3. Loudness

```bash
ffmpeg -i final.mp4 -af loudnorm=I=-14:TP=-1.5:print_format=summary -f null -
```
Check integrated LUFS and true peak. YouTube -14, podcast -16, broadcast -23.

### 4. Visual checks

- First frame: strong and correct (no black garbage).
- Last frame: intentional, loop point if looped.
- Text: every card readable at 480p and on a phone.
- Colour: no banding, consistent grade, skin tones sane.
- Motion: no dropped/duplicated frames at cuts.
- Logos: correct version, spelling, release date.

### 5. Audio checks

- Dialogue intelligible on a phone speaker.
- No clipping, no abrupt silence, no music cut mid-note.
- Sync: 3 random points checked by ear.

### 6. Captions

- Burned-in: no typos, inside safe area, not covered by UI.
- Sidecar: valid SRT/VTT, encoding UTF-8, timing within 1s.
- Translated: reviewed by a native speaker.

### 7. Content and legal

- [ ] No API keys, tokens, emails, customer names.
- [ ] No private windows/notifications in screen recordings.
- [ ] Music and footage licensed.
- [ ] Third-party logos used legally.
- [ ] Age rating content appropriate.
- [ ] No misleading claims or fabricated dates.

### 8. Platform compliance

- Duration within limit.
- File size within limit.
- Aspect ratio correct.
- Thumbnail dimensions and text.
- Metadata: title length, tags, chapters starting at 0:00.

### 9. Playback matrix

Test on: desktop browser, phone browser, the target app (YouTube/TikTok), and offline player. Playback can differ from the file.

### 10. Sign-off

```
File:
Spec:
Probe: PASS/FAIL
Decode: PASS/FAIL
Loudness: -14.2 LUFS / -1.3 dBTP
Visual: PASS
Audio: PASS
Captions: PASS
Legal: PASS
Platform: PASS
Verdict: SHIP / FIX (list)
```

## Expected outputs

- Probe report.
- Decode + loudness results.
- Visual/audio/caption check notes.
- Content and licence checklist.
- Ship/fix verdict with reasons.

## Quality checklist

- [ ] Probe matches spec.
- [ ] Zero decode errors.
- [ ] Loudness measured.
- [ ] Text readable at phone size.
- [ ] Sync spot-checked.
- [ ] No secrets/PII.
- [ ] Assets licensed.
- [ ] Platform limits met.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Trusting the editor preview | wrong export | probe the file |
| VFR source | audio drift | force CFR |
| Missing faststart | slow web start | `+faststart` |
| Wrong date in title card | embarrassment | check against source |
| Unlicensed music | takedown | licence ledger |

## Verification requirements

- Probe output attached.
- Decode clean.
- Watch on a phone.
- Confirm licences.

## References

- `ffmpeg-automation-engineer`, `youtube-video-producer`, `audio-design-engineer`,
  `subtitle-voiceover-producer`.
