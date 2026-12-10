# MCP Tool Design

## Naming
- Verb + object: `get_issue`, `run_tests`, `search_docs`.
- No god tools (`manage_everything(action)`).
- Stable names; renaming breaks prompts.

## Description
State: what it does, when to use it, what it returns, what it does NOT do.
```
get_issue - Fetch one GitHub issue by number. Read-only.
Returns {title, body, state, labels, comments[]}.
Use when you need the issue text; use search_issues to find it first.
```

## Schema
```json
{
  "type": "object",
  "properties": {
    "repo": {"type": "string", "description": "owner/name", "examples": ["acme/app"]},
    "number": {"type": "integer", "minimum": 1},
    "include_comments": {"type": "boolean", "default": false}
  },
  "required": ["repo", "number"],
  "additionalProperties": false
}
```

## Output
- Structured JSON in a text block, or a typed content block.
- Bounded: truncate at N items/chars with `"truncated": true` and a cursor.
- No secrets, tokens, cookies, or full file dumps.

## Errors
```
"repo must be owner/name; got 'acme'"
"issue 999 not found in acme/app"
"rate limited; retry after 30s"
```
Never return a stack trace with paths or tokens.

## Safety
- Read-only by default.
- Writes: `dry_run` default true, or explicit confirmation.
- Paths confined to a root; no shell interpolation.
- Per-user auth, not a global admin token.

## Testing
- [ ] Happy path.
- [ ] Missing/invalid args.
- [ ] Path traversal.
- [ ] Huge output truncation.
- [ ] Permission denied.
- [ ] Injection through returned content (treated as data).

## Registration
```jsonc
{
  "mcp": {
    "my-server": { "type": "local", "command": ["node", "/abs/server.js"], "enabled": true }
  }
}
```
