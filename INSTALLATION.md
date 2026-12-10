# INSTALLATION

DEVCORE stores every skill as `.opencode/skills/<skill-id>/SKILL.md`. Any tool
that reads the Agent Skills format can use the same directories. Pick the section
for your agent.

## What gets installed

```
.opencode/skills/
├── roblox-master-engineer/
│   └── SKILL.md
├── blender-asset-engineer/
│   └── SKILL.md
└── ...
```

Forty directories. Skills may carry `references/`, `scripts/` and `templates/`
subdirectories; keep them together — paths inside a skill are relative to its own
directory.

## OpenCode

### Project-level (recommended)

Skills apply only to the current project.

```bash
cd /path/to/your-project
mkdir -p .opencode
cp -R /path/to/DEVCORE/.opencode/skills .opencode/skills
```

OpenCode also scans `.opencode/skills` upward from the working directory, so a
repository root install covers its subdirectories.

### Global

```bash
mkdir -p ~/.config/opencode/skills
cp -R /path/to/DEVCORE/.opencode/skills/* ~/.config/opencode/skills/
```

### Additional source directories

Point OpenCode at the repository without copying, using `opencode.json` or
`opencode.jsonc`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["~/projects/DEVCORE/.opencode/skills"]
}
```

Relative paths resolve from the working directory; `~/` resolves from home.

### Selective install

```bash
DEST=".opencode/skills"
for s in roblox-master-engineer multiplayer-security-auditor game-economy-balancer; do
  mkdir -p "$DEST"
  cp -R "DEVCORE/.opencode/skills/$s" "$DEST/"
done
```

### Verify discovery

Start a session and ask for something the skill covers, for example:
“Audit this Roblox remote for exploitability.” The agent should load
`multiplayer-security-auditor` or `roblox-master-engineer`. If it does not, name the
skill explicitly: “use the `multiplayer-security-auditor` skill”.

Check that the frontmatter parses:

```bash
head -8 .opencode/skills/roblox-master-engineer/SKILL.md
```

## Claude Code

```bash
mkdir -p ~/.claude/skills          # global
# or
mkdir -p .claude/skills            # project

cp -R DEVCORE/.opencode/skills/* <destination>/
```

Claude Code reads `SKILL.md` frontmatter (`name`, `description`) and loads the
body on demand. No conversion is needed.

## Other Agent Skills–compatible tools

Copy the skill directories into whatever directory the tool scans
(`.agents/skills`, `.agent/skills`, or a configured path). Requirements:

- `SKILL.md` at the directory root.
- YAML frontmatter with `name` and `description`.
- Relative paths inside the skill resolve from the skill directory.

`compatibility` in the frontmatter lists the tools a skill was written for. It is
informational; the format is the same.

## AntiGem

AntiGem runs an OpenCode-compatible harness. Install into the project's
`.opencode/skills/`:

```bash
mkdir -p "$HOME/projects/<project>/.opencode"
cp -R /path/to/DEVCORE/.opencode/skills "$HOME/projects/<project>/.opencode/"
```

Skills that depend on desktop tooling (a browser, a GUI Blender install) will
describe that dependency in their prerequisites; the text still loads, but the
verification steps may not be runnable on the device.

## How skills are loaded

1. The agent sees each skill's `name` and `description`.
2. When a description matches the task, the agent loads `SKILL.md`.
3. The agent may open files under `references/` or run `scripts/` if the skill
   instructs it to.

Nothing runs automatically at install time. There is no daemon, no hook, no
network service.

## Updating

```bash
cd DEVCORE && git pull
# then re-copy the directories you installed
cp -R .opencode/skills/<id> /path/to/project/.opencode/skills/
```

Imported skills change upstream; read `UPSTREAM.md` in the skill directory for the
current commit and update notes.

## Removing

```bash
rm -rf .opencode/skills/<skill-id>
```

Nothing else references a skill by path, so removal is clean. If you added a
`skills` entry to `opencode.json`, remove it too.

## Compatibility matrix

| Agent | Discovery path | Format | Tested |
| --- | --- | --- | --- |
| OpenCode | `.opencode/skills`, `~/.config/opencode/skills` | `SKILL.md` + frontmatter | Yes — structure and frontmatter validated locally |
| Claude Code | `.claude/skills`, `~/.claude/skills` | same | Format-compatible; not executed in this environment |
| AntiGem | `.opencode/skills` | same | Format-compatible; not executed in this environment |
| Generic Agent Skills | configured | same | See `references/agent-skills-format.md` |

“Tested” means the repository's validator and self-tests were run against the
files. It does not mean every agent was launched, because this environment had no
installed agent CLI to drive.

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| Skill not listed | wrong directory | confirm `<root>/<id>/SKILL.md` |
| Skill listed but not used | weak description match | name the skill in the prompt |
| `name` shows as the folder | missing frontmatter | restore the YAML block |
| Relative reference missing | copied only `SKILL.md` | copy the whole directory |
| Two skills with the same ID | duplicate install | keep one source; later source wins |
