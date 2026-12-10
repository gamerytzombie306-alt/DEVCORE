---
name: subtitle-voiceover-producer
description: Produce subtitles and voiceover - transcription, SRT/VTT timing, translation, style guides, TTS vs human VO, and accessibility. Use for captioning videos, localising content, or generating narration.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: video
  devcore/version: 1.0.0
  devcore/modes: [VIDEO_PRODUCTION]
---

# Subtitle and Voiceover Producer

Captions are **read at speed while watching**. Two lines, 42 characters, 1-7 seconds. Anything else is a wall of text.

## When to use this skill

- Captioning a video (accessibility, silent autoplay).
- Translating subtitles.
- Generating voiceover (TTS or human).
- Building a style guide for a channel.
- Fixing auto-generated captions.

## Required inputs

1. Video/audio and its language.
2. Target languages.
3. Style guide (platform conventions, brand).
4. Voice direction (tone, pace, accent) for VO.
5. Rights: who owns the voice, music, script.

## Subtitle rules

| Rule | Value |
| --- | --- |
| Max chars per line | 42 (Latin), 2 lines max |
| Duration | 1.0-7.0 s |
| Reading speed | ≤ 17-20 chars/s (adults), lower for kids |
| Min gap | 2 frames between cues |
| Sync | start ≥ 100 ms before speech, end after |
| Punctuation | keep sentence punctuation; no trailing commas |

Break at natural clause boundaries, never split an article from its noun or a name across lines.

## Workflow

### 1. Transcribe accurately

```bash
whisper audio.mp4 --model medium --language en --output_format srt
```
Then **fix by hand**: names, jargon, numbers, homophones, filler removal. Auto captions are a draft, not a deliverable.

### 2. Segment and time

- Split long cues at sentence/clause boundaries.
- Avoid cues shorter than 1s or longer than 7s.
- Shift to match the waveform, not the ASR guess.
- Keep sound descriptions for non-speech: `[laughs]`, `[music]`.

### 3. Format

SRT:
```
1
00:00:01,000 --> 00:00:03,500
First line of the caption
second line

2
...
```
VTT adds styling and positioning:
```
WEBVTT

00:01.000 --> 00:03.500 line:90% align:center
<v Narrator>First line
```

### 4. Translate

- Translate meaning, not words.
- Respect the target line length (German expands, Japanese contracts).
- Keep speaker labels.
- Have a native speaker review, especially for jokes and idioms.
- Never machine-translate without review for published content.

### 5. Style guide

```yaml
font: Inter SemiBold
size: 28 @1080p (scale with resolution)
colour: "#ffffff"
outline: 2px black (or box 80% opacity)
position: bottom centre, above platform UI
emphasis: accent colour on numbers/key words
```

### 6. Voiceover

Choose:
| Option | When | Trade-off |
| --- | --- | --- |
| Human VO | brand, emotion, ads | cost, scheduling |
| TTS | drafts, placeholders, scale | robotic, pronunciation errors |
| Cloned voice | **only with written consent** of the voice owner | ethical/legal |

Script for speech: short sentences, phonetic names written out, breath marks.

```bash
# TTS example (offline, e.g. piper)
echo "Text" | piper --model en_US-lessac-medium.onnx --output_file vo.wav
# then align and duck music
```

### 7. Accessibility

- Captions for all dialogue.
- Include speaker identification when multiple speakers.
- Describe important non-speech sounds.
- Provide a transcript file.
- Check contrast and size on a phone.
- Support "captions off" gracefully.

### 8. QA

- Read at 1x: is every cue readable?
- Check sync on 5 random points.
- Check special characters rendering (em dash, accents, CJK).
- Check line breaks on a phone.
- Spell-check names.

## Expected outputs

- Corrected SRT/VTT per language.
- Style guide applied.
- Voiceover audio + script.
- Transcript.
- QA notes.

## Quality checklist

- [ ] Manual correction, not raw ASR.
- [ ] ≤ 42 chars/line, ≤ 2 lines.
- [ ] Reading speed within limit.
- [ ] Sync verified.
- [ ] Translation natively reviewed.
- [ ] Special characters render.
- [ ] Phone-size checked.
- [ ] Voice rights documented.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Raw ASR | garbled names | manual edit |
| Three-line cues | unreadable | split/shorten |
| Late cues | off feel | waveform align |
| Machine translation | nonsense idioms | native review |
| Cloned voice without consent | legal harm | written consent only |

## Verification requirements

- Playback with captions at phone size.
- Sync spot checks.
- Native review for translations.
- Consent records for any voice clone.

## References

- `youtube-video-producer`, `shorts-reels-producer`, `audio-design-engineer`.
