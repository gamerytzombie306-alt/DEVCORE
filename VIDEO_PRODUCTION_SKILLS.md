# VIDEO_PRODUCTION_SKILLS

Video, cinematic and synthetic-media workflows in DEVCORE V2.

## Original video skills (10)

| Skill | Deliverable |
| --- | --- |
| `youtube-video-producer` | Long-form: package, script, edit, publish |
| `shorts-reels-producer` | Vertical shorts with hook, captions, loop |
| `cinematic-trailer-editor` | Trailers with beat structure and platform variants |
| `ffmpeg-automation-engineer` | Reproducible encodes, concat, loudness, batch |
| `motion-graphics-designer` | Kinetic type, logo reveals, data animation |
| `audio-design-engineer` | SFX, ambience, mix, loudness, Roblox sound |
| `subtitle-voiceover-producer` | Captions, translation, TTS/human VO |
| `video-qa-specialist` | Technical and content QA before delivery |
| `roblox-machinima-director` | Machinima: staging, camera, capture, edit |
| `anime-style-animation-director` | Non-explicit stylised animation timing |

## Original cinematic and character skills

| Skill | Deliverable |
| --- | --- |
| `cinematic-camera-director` | Shot lists, lenses, moves, previs |
| `vfx-particle-director` | Effects, particles, compositing |
| `facial-animation-director` | Lip-sync and expressions |
| `character-consistency-director` | Consistent characters across shots |
| `synthetic-media-provenance` | C2PA, manifests, disclosure |
| `synthetic-media-detection` | Calibrated authenticity assessment |
| `consented-likeness-workflow` | Documented, revocable likeness use |

## Imported video and motion skills

| Skill | Source | Use |
| --- | --- | --- |
| `video-composition` | aminghaseminia (MIT) | FFmpeg assembly, overlays, loudness, QA |
| `remotion-motion-graphics` | aminghaseminia (MIT) | React/Remotion 2D video |
| `motion-studio` | aminghaseminia (MIT) | End-to-end animation orchestration |
| `motion-design` | aminghaseminia (MIT) | Art direction, storyboards, timing |
| `manim-animation` | aminghaseminia (MIT) | Mathematical/technical animation |
| `motion-art-direction`, `motion-effects`, `beat-sync-editing`, `diagram-animation`, `shot-composition`, `cinematic-previs` | VisualxIntelligence (MIT) | Craft and previs |

## Production pipeline

```
idea -> package -> script -> shot plan -> assets (3D / graphics / footage)
     -> edit -> sound -> graphics/captions -> grade -> QA -> publish -> measure
```

Each stage has a skill; the pipeline is orchestrated by `motion-studio` or a
workflow of your choice.

## Format presets

| Format | Aspect | Length | Notes |
| --- | --- | --- | --- |
| YouTube long-form | 16:9 | 8-30 min | chapters, end screen |
| Shorts / Reels | 9:16 | 15-60 s | hook in 2 s, captions |
| Trailer | 16:9 / 9:16 | 30-90 s | music-led |
| Explainer | 16:9 | 1-5 min | one idea per scene |
| Roblox machinima | 16:9 | 1-10 min | private server capture |
| Music video | 16:9 / 9:16 | track length | beat-synced |

## Tool prerequisites

| Tool | Used by | Link |
| --- | --- | --- |
| FFmpeg / FFprobe | ffmpeg-automation, video-qa, video-composition, audio | <https://ffmpeg.org> |
| Blender | 3D animation, machinima assets | <https://www.blender.org> |
| Node 18+ | Remotion | <https://nodejs.org> |
| Python + LaTeX | Manim | <https://www.manim.community> |
| Whisper | transcription | <https://github.com/openai/whisper> |
| A DAW / Audacity | audio design | <https://www.audacityteam.org> |

## Synthetic media policy

- AI-assisted video is labelled and, where possible, carries Content Credentials
  (`synthetic-media-provenance`).
- Likeness and voice require signed, scoped, revocable consent
  (`consented-likeness-workflow`).
- No sexual or intimate synthetic content of any person, no impersonation, no
  deception about real events.
- Detection reports state confidence and limitations; they never publicly accuse
  a person from a single detector score (`synthetic-media-detection`).
