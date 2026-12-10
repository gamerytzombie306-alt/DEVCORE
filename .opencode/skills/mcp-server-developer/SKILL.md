---
name: mcp-server-developer
description: Build Model Context Protocol servers - tools, resources, prompts, transport, schemas, auth, tests and client integration. Use when exposing a service or codebase to an AI agent, writing an MCP tool, or debugging an MCP connection.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: ai-engineering
  devcore/version: 1.0.0
  devcore/modes: [AI_ENGINEERING]
---

# MCP Server Developer

An MCP server is an **API for a model**, not for a human. Design for a caller that cannot see the UI, cannot ask a follow-up in the middle of a tool call, and will hallucinate arguments.

## When to use this skill

- Exposing an internal service, database or repo to an agent.
- Writing a custom MCP tool for a workflow.
- An MCP client cannot connect or a tool is never called.
- Auditing the permissions of an existing MCP server.

## Required inputs

1. The capability to expose (read issue, query DB, run test, fetch doc).
2. The consumers (OpenCode, Claude Code, other clients).
3. Auth model and data sensitivity.
4. Transport: stdio (local) or HTTP (remote).
5. The operations that must **never** be exposed (delete, deploy, pay).

## Design rules

- **One tool, one job.** `get_issue`, not `manage_issues(action, ...)`.
- **Descriptions are the UI.** Say what it does, when to use it, and what it returns.
- **Schema is a contract.** Typed fields, enums, required, defaults, examples.
- **Read before write.** Prefer read-only tools; add writes only with confirmation.
- **Bounded output.** Truncate with a marker and pagination params.
- **Errors are instructions.** `"repo must be owner/name; got 'foo'"`.
- **No secrets in output.** Redact tokens, cookies, keys.

## Workflow

### 1. Inventory capabilities and permissions

| Tool | Side effect | Permission | Rate limit | Confirmation |
| --- | --- | --- | --- | --- |
| `read_file` | none | repo read | 60/min | no |
| `run_tests` | CPU | sandbox | 5/min | no |
| `create_issue` | external write | tracker write | 10/min | yes |

Anything with an external side effect needs confirmation or an explicit `dry_run`.

### 2. Scaffold (TypeScript SDK or Python SDK)

```ts
// server.ts (TypeScript, @modelcontextprotocol/sdk)
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const server = new McpServer({ name: "devcore-demo", version: "1.0.0" });

server.tool(
  "count_lines",
  "Count lines in a UTF-8 text file. Read-only. Returns { lines }.",
  { path: z.string().describe("Path relative to the repo root") },
  async ({ path }) => {
    const lines = (await readFile(safeJoin(ROOT, path), "utf8")).split("\n").length;
    return { content: [{ type: "text", text: JSON.stringify({ lines }) }] };
  },
);

await server.connect(new StdioServerTransport());
```

Python equivalent uses `mcp.server.fastmcp.McpServer` or the low-level `Server`.

### 3. Enforce path and input safety

```ts
function safeJoin(root: string, rel: string) {
  const p = path.resolve(root, rel);
  if (!p.startsWith(path.resolve(root) + path.sep)) throw new Error("path escapes root");
  return p;
}
```

Never pass model-provided strings to a shell. If a tool must run commands, use an
allowlist of binaries and argument arrays, no shell interpolation.

### 4. Resources and prompts

- Resources: stable URIs (`repo://README.md`), mime types, read-only.
- Prompts: parameterised templates exposed by name.
- Keep resources small; let the client page.

### 5. Auth and transport

| Transport | Auth | Use |
| --- | --- | --- |
| stdio | process trust | local dev tools |
| HTTP | bearer/OAuth | shared services |

For HTTP: validate tokens on every request, scope per user, never a global admin
token, and rate limit.

### 6. Test

- Unit: schema validation, path traversal, bad input, truncation.
- Integration: connect a real client and call each tool.
- Negative: unknown tool, wrong types, huge payload, permission denied.
- Security: injection through tool arguments and through content the tool returns
  (a tool that returns a web page is a data source, not an instruction source).

```bash
npx @modelcontextprotocol/inspector   # interactive client
```

### 7. Register with a client

```jsonc
// opencode.jsonc / MCP client config
{
  "mcp": {
    "devcore-demo": {
      "type": "local",
      "command": ["node", "/abs/path/server.js"],
      "enabled": true
    }
  }
}
```

Document the exact command and required environment variables (names only).

### 8. Version and observe

- Semantic version per tool behaviour change.
- Log tool calls: name, args hash, duration, status; never secrets.
- Deprecate tools with a notice period.

## Expected outputs

- Permission inventory.
- Server implementation with typed schemas and safe paths.
- Test suite (positive, negative, security).
- Client registration snippet.
- Tool reference documentation.

## Quality checklist

- [ ] Tool names are verbs and descriptions explain when to use them.
- [ ] Every input validated; paths confined.
- [ ] No shell interpolation of model input.
- [ ] External writes confirmed or dry-run.
- [ ] Output bounded and redacted.
- [ ] Errors actionable.
- [ ] Tests cover bad input.
- [ ] Client integration verified end to end.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| God tool | model cannot choose | split by job |
| Vague description | never invoked | state when/why |
| Path traversal | reads /etc/passwd | confine to root |
| Shell from model string | RCE | allowlist + argv |
| Unbounded output | context blowup | truncate + page |
| No confirmation on write | deleted data | confirm/dry-run |

## Verification requirements

- Connect a real client and invoke every tool once.
- Run the negative/security tests.
- Confirm tool output contains no secrets.

## References

- `../../../references/mcp-tool-design.md`
- Spec: <https://modelcontextprotocol.io> · Servers catalogued:
  `modelcontextprotocol/servers` (see SOURCE_CATALOG.md).
- `ai-agent-engineer`, `api-integration-engineer`, `ai-app-security-tester`.
