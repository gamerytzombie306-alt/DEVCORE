# SOURCE_PROVENANCE

Provenance registry for every upstream source consulted during DEVCORE V2.

Format per entry (one Markdown file in `sources/provenance/<owner__repo>.md`):

```markdown
# Source: owner/repo

- Repository: https://github.com/owner/repo
- Default branch commit (at check): `<sha>`
- Check date: YYYY-MM-DD
- Licence: SPDX id + file path + full text stored in licenses/
- Format: Agent Skills (SKILL.md) | Claude commands | docs site | application | other
- Compatibility: OpenCode / Claude Code / agent-skills / unknown
- Skills imported: `<id>` at commit `<sha>`
- Checksums: see `sources/provenance/<owner__repo>.checksums.json`
- Executable scripts: none / reviewed (list)
- Network calls at runtime: none / declared (list)
- Prompt-injection check: clean / concern
- Decision: IMPORTED | CATALOGUED | REJECTED
- Reason: prose
```

Rules:
- No entry without a fetched licence text.
- No import without SHA-256 checksums for every copied file.
- No executable script run during import review.
- No third-party credentials or API keys embedded.
