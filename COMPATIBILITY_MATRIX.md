# COMPATIBILITY_MATRIX

Agents supported and per-skill tool prerequisites. `compatibility` in
frontmatter is informational; the format (a directory with `SKILL.md`) is what
matters.

## Agents

| Agent | Discovery path | Status | Notes |
| --- | --- | --- | --- |
| OpenCode | `.opencode/skills/`, `~/.config/opencode/skills/` | Primary | Validated structurally (167 skills parse) |
| Claude Code | `.claude/skills/`, `~/.claude/skills/` | Compatible | Same Agent Skills format; not launched here |
| AntiGem | `.opencode/skills/` | Compatible | OpenCode-compatible harness |
| Generic Agent Skills | configured path | Compatible | Flat `<id>/SKILL.md` layout |

"Validated" means the repository's validator and link checker ran against the
files. No agent CLI was available in the build environment to launch each one.

## Tool prerequisites for V2 skills

Skills are text; tools are needed only to *execute* their workflows.

| Skill | Tool | Needed for | Present in build env? |
| --- | --- | --- | --- |
| `ffmpeg-automation-engineer` | ffmpeg, ffprobe | encode, probe, concat | no (BLOCKED) |
| `video-qa-specialist` | ffmpeg, ffprobe | technical QA | no (BLOCKED) |
| `video-composition` | ffmpeg, ffprobe | assembly | no (BLOCKED) |
| `remotion-motion-graphics` | Node 18+, Chrome | render | node yes, renderer no |
| `manim-animation` | Python, FFmpeg, LaTeX | render | python yes, rest no |
| `blender-*` | Blender 3.6+/5.x | bpy execution | no (BLOCKED) |
| `motion-capture-pipeline` | Blender/Unity/Unreal | retarget | no (BLOCKED) |
| `facial-animation-director` | Blender | shape keys | no (BLOCKED) |
| `wireless-security-lab` | monitor-mode adapter, aircrack-ng | capture | no (BLOCKED) |
| `malware-analysis-sandbox` | VM, Procmon, Wireshark | dynamic analysis | no (BLOCKED) |
| `digital-forensics-investigator` | sleuthkit, volatility | analysis | no (BLOCKED) |
| `reverse-engineering-analyst` | Ghidra, gdb | analysis | no (BLOCKED) |
| `browser-automation-engineer` | Playwright/Puppeteer | automation | no (package not installed) |
| `local-model-integrator` | llama.cpp/Ollama/vLLM | inference | no (BLOCKED) |
| `mcp-server-developer` | Node or Python | server | yes (node, python3) |
| `rag-systems-engineer` | vector store, embeddings | retrieval | no (BLOCKED) |
| `computer-use-workflows` | VM/desktop | execution | no (BLOCKED) |
| `ai-app-security-tester` | Python, target app | testing | python yes, target no |
| `agent-memory-systems` | none | design | yes |
| `ai-evaluation-engineer` | Python | harness | yes |
| `competition-*`, `business-*`, `marketing-*` | none | planning | yes |
| `youtube-video-producer`, `shorts-reels-producer`, `cinematic-trailer-editor` | an NLE (any) | editing | no (BLOCKED) |
| `audio-design-engineer` | DAW/Audacity, ffmpeg | mix | no (BLOCKED) |
| `subtitle-voiceover-producer` | Whisper, TTS | captions/VO | no (BLOCKED) |
| `roblox-machinima-director` | Roblox Studio | capture | no (BLOCKED) |

BLOCKED means "could not be executed in this environment", not "broken". Each
skill documents its own verification steps so you can run them where the tool
exists.

## Platform prerequisites

| Platform | Required |
| --- | --- |
| Any agent | filesystem access to the skills directory |
| Shell-based skills | bash/zsh, git |
| Python tooling | Python 3.10+ (3.14 used here), stdlib only |
| Node tooling | Node 18+ |
| Roblox workflows | Roblox Studio, Rojo optional |
| Android/mobile | Android SDK/adb, a device or emulator |

## Known incompatibilities

- Skills that call GUI tools (Blender, Studio) cannot run fully headless; they
  must be driven by a human or by a headless-capable script.
- Some imported upstream skills reference sibling skills not shipped here; the
  link checker reports them as `skipped upstream-external` (8 links).
- `unlock`/`unlock-plus` require Python ML dependencies not installed here and
  are outside the routed modes.
