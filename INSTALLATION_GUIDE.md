# INSTALLATION_GUIDE

How to install DEVCORE V2 (167 skills) and the optional `model-lab` module.

Every skill is a directory containing `SKILL.md`. There is no daemon, no hook and
no network service. Tools (Blender, FFmpeg, Playwright...) are only needed to
execute a skill's workflow, never to load it.

## OpenCode

### Project-level (recommended)

```bash
cd /path/to/your-project
mkdir -p .opencode
cp -R /path/to/DEVCORE/.opencode/skills .opencode/skills
```

OpenCode scans `.opencode/skills` from the working directory upward, so a root
install covers subdirectories.

### Global

```bash
mkdir -p ~/.config/opencode/skills
cp -R /path/to/DEVCORE/.opencode/skills/* ~/.config/opencode/skills/
```

### Reference without copying

```jsonc
// opencode.jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["~/projects/DEVCORE/.opencode/skills"]
}
```

### Install one routing profile only

A mode is a curated set of skills (`modes/modes.json`, rendered in `MODES.md`).
To install just one:

```bash
python3 - <<'EOF'
import json, shutil, os
mode = "VIDEO_PRODUCTION"                     # change this
src = "DEVCORE/.opencode/skills"
dst = ".opencode/skills"
skills = json.load(open("DEVCORE/modes/modes.json"))["modes"][mode]["skills"]
os.makedirs(dst, exist_ok=True)
for s in skills:
    shutil.copytree(os.path.join(src, s), os.path.join(dst, s), dirs_exist_ok=True)
print(f"installed {len(skills)} skills for {mode}")
EOF
```

This keeps the context small: fewer skill descriptions are advertised per session.

## Claude Code

```bash
mkdir -p ~/.claude/skills         # global
# or: mkdir -p .claude/skills     # project
cp -R DEVCORE/.opencode/skills/* <destination>/
```

## AntiGem

AntiGem runs an OpenCode-compatible harness:

```bash
mkdir -p "$HOME/projects/<project>/.opencode"
cp -R /path/to/DEVCORE/.opencode/skills "$HOME/projects/<project>/.opencode/"
```

## Other Agent Skills tools

Copy skill directories into the configured discovery path. Requirements:
`SKILL.md` at the directory root, YAML frontmatter with `name` and `description`,
and relative paths that resolve inside the skill directory.

## Verify

```bash
# the file exists and frontmatter parses
head -8 .opencode/skills/roblox-master-engineer/SKILL.md
# the whole installed tree is valid
python3 DEVCORE/scripts/validate_skills.py     # run from the DEVCORE repo
```

Then start a session and ask for an outcome ("audit this remote for exploits"),
or name the skill explicitly: "use the `multiplayer-security-auditor` skill".

## Tool prerequisites

| Workflow | Install |
| --- | --- |
| Video | `pkg install ffmpeg` or <https://ffmpeg.org> |
| 3D | Blender <https://www.blender.org> |
| Browser automation | `npm i -D @playwright/test && npx playwright install` |
| Local models | Ollama / llama.cpp / vLLM |
| Roblox | Roblox Studio, Rojo optional |
| Security labs | nmap, ffuf, sqlmap, Burp/ZAP, aircrack-ng, Ghidra, Volatility, Sleuthkit |

Many security tools are GPL/AGPL: install them for your own use; DEVCORE does not
bundle them.

## model-lab (optional module)

`model-lab/` is a separate experimental module for local model behaviour work.
It is not part of the routed skill modes.

```bash
cat model-lab/SKILL.md        # read prerequisites first
```

`unlock` / `unlock-plus` are AGPL-3.0-or-later and are **not** covered by the
repository's MIT licence. If you redistribute DEVCORE, treat them as a separate
module (see `LICENSE_AUDIT.md`).

## Update

```bash
cd DEVCORE && git pull
# re-copy only what you installed
cp -R .opencode/skills/<id> /path/to/project/.opencode/skills/
```

Imported skills change upstream: read `UPSTREAM.md` in the skill for the pinned
commit and update by replacing the whole directory.

## Remove

```bash
rm -rf .opencode/skills/<skill-id>
```

Remove the `skills` entry from `opencode.json` too if you added one.

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| Skill not listed | wrong path | confirm `<root>/<id>/SKILL.md` |
| Listed but never used | weak description match | name the skill in the prompt |
| Name shows as folder | missing frontmatter | restore the YAML block |
| Reference missing | copied only `SKILL.md` | copy the whole directory |
| Two skills, same ID | duplicate install | keep one source; the later source wins |
| Tool command fails | prerequisite missing | see the table above |
