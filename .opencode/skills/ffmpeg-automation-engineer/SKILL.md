---
name: ffmpeg-automation-engineer
description: Build reliable FFmpeg pipelines - transcode, concat, overlay, subtitles, loudness, thumbnails and batch jobs - with probe-first validation and reproducible commands. Use when automating video processing, fixing broken exports, or preparing platform encodes.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: video
  devcore/version: 1.0.0
  devcore/modes: [VIDEO_PRODUCTION]
  devcore/tool_requires: [ffmpeg, ffprobe]
---

# FFmpeg Automation Engineer

FFmpeg fails silently in creative ways. **Probe first, encode second, verify after.**

## When to use this skill

- Batch transcoding or clipping a library.
- Concatenating clips with different codecs/resolutions.
- Burning subtitles, adding overlays, extracting audio.
- Normalising loudness for a platform.
- Generating thumbnails/previews automatically.

## Required inputs

1. Source files and their real properties (`ffprobe`, not the file extension).
2. Target spec: resolution, fps, codec, bitrate, audio layout.
3. Platform limits (duration, size).
4. Batch size and naming convention.
5. A disk budget: video intermediates are huge.

## Workflow

### 1. Probe before touching anything

```bash
ffprobe -v error -show_entries stream=index,codec_type,codec_name,width,height,r_frame_rate,duration \
  -show_entries format=duration,size,bit_rate -of json input.mp4
```

Record: video codec, resolution, fps, pix_fmt, audio codec, sample rate, duration.
Mismatched sources are the #1 cause of concat failures.

### 2. Normalise sources for concatenation

```bash
# re-encode each to the same spec first
ffmpeg -i in.mp4 -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30" \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -ar 48000 -ac 2 norm/01.mp4
# then concat
printf "file '%s'\n" norm/*.mp4 > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4
```

`-c copy` concat only works when codecs/parameters match exactly.

### 3. Encode with quality-based settings

```bash
# H.264 for compatibility
ffmpeg -i in.mp4 -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -movflags +faststart out.mp4
# H.265 smaller, less compatible
ffmpeg -i in.mp4 -c:v libx265 -crf 24 -tag:v hvc1 -c:a aac out.mp4
```

CRF is quality-targeted; bitrate is size-targeted. Use CRF for archives,
two-pass or capped CRF for strict platform limits.

### 4. Platform presets

```bash
# YouTube 1080p
ffmpeg -i in.mp4 -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart yt.mp4
# Shorts/Reels 9:16
ffmpeg -i in.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" \
  -c:v libx264 -crf 20 -c:a aac -b:a 192k short.mp4
```

### 5. Subtitles

```bash
# burn in
ffmpeg -i in.mp4 -vf "subtitles=captions.srt:force_style='FontName=Arial,FontSize=24,Outline=2'" -c:a copy out.mp4
# soft mux
ffmpeg -i in.mp4 -i captions.srt -c copy -c:s mov_text out.mp4
```

### 6. Loudness normalisation

```bash
# measure
ffmpeg -i in.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -
# apply with measured values (two-pass)
ffmpeg -i in.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=... -c:v copy out.mp4
```
Targets: -14 LUFS for YouTube/Spotify, -16 for podcasts, -23 EBU R128 broadcast.

### 7. Overlay and thumbnails

```bash
ffmpeg -i in.mp4 -i logo.png -filter_complex "[0:v][1:v]overlay=W-w-24:24" -c:a copy branded.mp4
ffmpeg -ss 00:00:05 -i in.mp4 -frames:v 1 -vf scale=1280:-1 thumb.jpg
```

### 8. Batch safely

```bash
for f in in/*.mp4; do
  out="out/$(basename "${f%.mp4}").mp4"
  [ -s "$out" ] && { echo "skip $out"; continue; }   # resume
  ffmpeg -nostdin -y -i "$f" -c:v libx264 -crf 20 -c:a aac "$out" || { echo "FAIL $f"; continue; }
done
```
Always `-nostdin` in loops, `-y` explicitly, and skip existing outputs for resumability.

### 9. Verify the output

```bash
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate -of json out.mp4
# compare duration to input (within 1 frame), streams present, size sane
ffmpeg -v error -i out.mp4 -f null -   # decode check: no errors
```

## Expected outputs

- Probe report of every source.
- Normalised intermediates.
- Final encodes with the exact command recorded.
- Verification report (duration, streams, decode errors).
- A reusable script with resume support.

## Quality checklist

- [ ] Sources probed, not assumed.
- [ ] Concat sources normalised.
- [ ] `yuv420p` for compatibility.
- [ ] `+faststart` for web playback.
- [ ] Audio loudness measured.
- [ ] Output decoded with zero errors.
- [ ] Batch job resumable.
- [ ] Commands recorded.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Concat with mismatched codecs | broken file | normalise first |
| No `-pix_fmt yuv420p` | plays nowhere | set it |
| Odd width/height | encoder error | scale even |
| `-c copy` with filters | filter ignored | re-encode |
| Loop reads stdin | batch stops | `-nostdin` |
| Trusting extension | wrong codec | ffprobe |

## Verification requirements

- `ffmpeg -v error -i out -f null -` returns clean.
- Duration matches within one frame.
- Play the output on a phone-sized player.

## References

- Imported: `video-composition` (aminghaseminia/blender-animation-skill, MIT).
- `video-qa-specialist`, `youtube-video-producer`, `shorts-reels-producer`.
