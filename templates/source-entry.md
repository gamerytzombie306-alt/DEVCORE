# Source Record: <owner/repo>

- Repository: https://github.com/<owner>/<repo>
- Licence: <SPDX id> (<path to licence file>)
- Last commit checked: `<sha>` on <YYYY-MM-DD>
- Stars / activity signal: <n> stars, last release <date>
- Category: <game-development | 3d-creative | engineering | ...>
- Skill/agent format: <frontmatter style, directory layout>
- Compatibility: <OpenCode | Claude Code | agent-skills | other>

## What it provides

Two or three sentences. What is genuinely useful, not marketing copy.

## Decision

- Status: IMPORTED | CATALOGUED | REJECTED
- Reason:
- Skills imported: `<id>` (commit `<sha>`)
- Redistribution: permitted | restricted (<reason>)

## Risk notes

- Executable scripts: <yes/no, what they do>
- Network calls at runtime: <yes/no>
- Prompt-injection check: <clean | concern>
- Dependencies: <count, notable>

## Update procedure

```bash
git clone --depth 1 https://github.com/<owner>/<repo>
# copy the skill directory, refresh UPSTREAM.md checksums
python3 scripts/validate_skills.py
```

## Last verified

<YYYY-MM-DD> — HTTP <status> on the repository page.
