# Agent Skills Format

## Canonical layout
```
<skill-id>/
  SKILL.md          # required
  references/       # optional detail
  scripts/          # optional deterministic helpers
  templates/        # optional scaffolds
  assets/           # optional static files
```

## Frontmatter
```yaml
---
name: Display Name
description: Capability + when to use it + symptoms.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: game-development
  devcore/version: 1.0.0
---
```

- `name` is a display label; the ID comes from the directory name.
- `description` is what the model sees before loading; keep it trigger-rich.
- Unknown fields are generally tolerated; do not rely on them for logic.

## Discovery (OpenCode)
| Scope | Paths |
| --- | --- |
| Global | `~/.config/opencode/skills` |
| Global compat | `~/.claude/skills`, `~/.agents/skills` |
| Project | `.opencode/skills` |
| Project compat | `.claude/skills`, `.agents/skills` |

Two forms are supported: `<source>/name.md` and `<source>/<name>/SKILL.md`.
Nesting is allowed (e.g. `skills/group/name/SKILL.md`); the ID is the directory
containing `SKILL.md`. Hidden directories and `node_modules` are skipped.

## Portability
- Claude Code: `~/.claude/skills` or `.claude/skills`.
- Agent Skills-compatible tools: copy the directory as-is.
- Some tools require flat `skills/<id>/SKILL.md` (no grouping); DEVCORE is flat.

## Sizes
- `SKILL.md` under ~500 lines; move detail to `references/`.
- `description` under ~1024 characters; front-load the trigger words.
- No secrets, credentials, or personal data.

## Validation checklist
- [ ] YAML parses.
- [ ] `name` and `description` present.
- [ ] Directory name is lowercase kebab-case and unique.
- [ ] Required sections exist.
- [ ] Relative links resolve.
- [ ] No placeholder text.
