# COMPATIBILITY_MATRIX

Agent and platform compatibility for DEVCORE V2 skills.

| Skill | OpenCode | Claude Code | agent-skills | Browser/tool deps | Network deps |
| --- | --- | --- | --- | --- | --- |
| `<id>` | yes | yes | yes | none | none |

Rules:
- `compatibility` in frontmatter is informational; the format is what matters.
- Skills requiring Blender, FFmpeg, Remotion, or a browser declare those as tool prerequisites.
- Skills requiring network (MCP servers, model endpoints, webhooks) declare endpoints.
- Security skills declare their authorization boundary and fail-closed behaviour.
- Lazy-loaded references keep context small; not every skill loads at once.
