# TEST_REPORT

Date: 2026-12-10
Scope: DEVCORE V2 (167 skills, modes, graph, registries, tooling).
Environment: Android/Termux, Python 3.14.10, Node 26, FFmpeg 9.1 (installed during
this session), no Blender, no desktop, no dedicated agent CLI.

Legend: **AUTOMATED** (script in `tests/` or `scripts/`, executed and passed),
**MANUALLY VERIFIED** (observed by the agent, evidence recorded), **BLOCKED**
(cannot run here, reason given), **NOT PERFORMED** (no procedure exists yet).

## Automated suites

| Suite | Command | Result | Evidence |
| --- | --- | --- | --- |
| Skill validation | `python3 scripts/validate_skills.py` | AUTOMATED PASS | `skills: 167 (original: 65, imported: 102)`, `OK: 167 skills validated, 0 warning(s)` |
| Link check | `python3 scripts/check_links.py` | AUTOMATED PASS | `local links checked: 838, broken: 0, skipped upstream-external: 8` |
| Secret scan | `python3 scripts/scan_secrets.py` | AUTOMATED PASS | `files scanned: 935, findings: 0` |
| Routing modes | `python3 scripts/build_modes.py --check` | AUTOMATED PASS | 13 modes, all skill ids exist |
| Skill graph | `python3 scripts/build_graph.py --check` | AUTOMATED PASS | 167 skills, 4 requires edges, no cycle |
| Provenance registries | `python3 scripts/build_provenance.py --check` | AUTOMATED PASS | 14 upstreams, 102 imports |
| Skill index | `python3 scripts/build_index.py --check` | AUTOMATED PASS | up to date |
| Source catalogue | `python3 scripts/build_catalog.py --check` | AUTOMATED PASS | 69 sources |
| Self-tests | `python3 tests/test_devcore.py` | AUTOMATED PASS | `371 passed, 0 failed` |

The self-tests include `py_compile` of every Python file (including imported bpy
helper scripts), the negative test proving the validator rejects a malformed
skill, and structural assertions on the skill tree.

## Import integrity

| Check | Result |
| --- | --- |
| SHA-256 checksums of every imported file | AUTOMATED PASS - validator re-hashes all imports on every run |
| Imported skills with `UPSTREAM.md` | 102 |
| Upstream repositories | 14 |
| Local edits to imported files | none (checksums match) |

## Manually verified

| Test | Result | Evidence |
| --- | --- | --- |
| Shallow-clone and inspect 8 V2 candidates | VERIFIED | licences, formats and risk recorded in `sources/security-review.csv` |
| Reject skills without frontmatter | VERIFIED | `bb-report`, `bb-verify`, `bb-handoff` removed; recorded in `REJECTED_CANDIDATES.md` |
| Deduplicate blender skills against V1 | VERIFIED | 25 new IDs imported; 3 existing preserved with original provenance |
| Generated docs reproducible | VERIFIED | `--check` modes for MODES, graph, provenance, index, catalog |

## Real video-production test (EXECUTED)

FFmpeg 9.1 was installed in the environment, so the `ffmpeg-automation-engineer` /
`video-qa-specialist` workflow was executed for real on a generated clip:

```bash
ffmpeg -f lavfi -i "testsrc2=duration=3:size=640x360:rate=30" \
       -f lavfi -i "sine=frequency=440:duration=3" \
       -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest src.mp4
ffprobe ... src.mp4                      # 640x360 h264 30fps, aac, 3.00s
ffmpeg -i src.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" \
       -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -movflags +faststart vertical.mp4
ffmpeg -i vertical.mp4 -vf "subtitles=subs.srt:force_style='FontSize=24,Outline=2'" captioned.mp4
ffmpeg -i captioned.mp4 -af loudnorm=I=-14:TP=-1.5:print_format=summary -f null -
ffmpeg -v error -i captioned.mp4 -f null -        # decode check
```

| Check | Result |
| --- | --- |
| Probe | PASS - h264 640x360 30/1, aac, 3.00 s |
| 9:16 encode | PASS - 1080x1920 h264 + aac, faststart |
| Subtitle burn-in | PASS - captioned.mp4 produced |
| Decode integrity | PASS - no errors |
| Thumbnail extraction | PASS - thumb.jpg |
| Loudness | **FINDING** - -21.8 LUFS / -17.8 dBTP, below the -14 LUFS target for web. The QA skill correctly flags this; a normalisation pass is required. |

This validates the tooling and the QA criteria, not a full creative edit.

## Blocked

| Test | Why blocked | How to run it |
| --- | --- | --- |
| Blender animation render | Blender is not installed; it is a large desktop/GPU application not available in this Termux environment | install Blender 5.x, run a `blender-*` skill with a small scene, e.g. `blender -b scene.blend -a` |
| bpy script execution | requires the `bpy` module inside Blender | paste `blender-core/scripts/run_in_blender.py` into Blender |
| Wireless capture | no monitor-mode adapter in this environment | `wireless-security-lab` with an authorized AP and adapter |
| Malware dynamic analysis | no isolated VM available | `malware-analysis-sandbox` on a dedicated sandbox host |
| Digital forensics tooling | sleuthkit/volatility not installed | install per `COMPATIBILITY_MATRIX.md` |
| Reverse engineering | Ghidra/gdb not installed | install, use `reverse-engineering-analyst` |
| Browser automation | Playwright not installed | `npm i -D @playwright/test && npx playwright install` |
| Local model inference | no model runtime/weights | `local-model-integrator` on suitable hardware |
| OpenCode/Claude Code session discovery | no agent CLI in the environment | copy `.opencode/skills` into a project and launch the agent |

## Not performed

| Test | Reason |
| --- | --- |
| Remote URL checking | `check_links.py --remote` was not run; upstream URLs were verified individually during research (`sources/source-status.csv`) |
| Real Roblox Studio capture | Studio is not available |
| Real hardware mobile FPS capture | no target device attached |

## Honest summary

- What is proven: the repository is structurally valid, internally consistent,
  reproducible, secret-free, licence-registered, and the video toolchain works.
- What is not proven: that every skill improves an agent's output in a live
  session, and that Blender/wireless/forensics workflows execute. Those need the
  tools and a real agent, and are marked BLOCKED rather than claimed.
