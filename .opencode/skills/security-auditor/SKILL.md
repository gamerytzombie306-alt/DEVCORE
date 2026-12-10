---
name: security-auditor
description: Audit code, applications and AI-agent setups for security defects — threat modelling, OWASP, authn/authz, input handling, secrets, SSRF, prompt injection and supply chain. Use before release, when handling untrusted input, or when asked for a security review.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: security
  devcore/version: 1.0.0
---

# Security Auditor

Security review is **finding unchecked assumptions**. Enumerate them, test them,
rank them, and prove the fixes.

## When to use this skill

- Before publishing an app, API, agent or game.
- Adding authentication, file uploads, webhooks or LLM tools.
- A dependency or secret-handling concern.
- Preparing a private vulnerability report.

## Scope and ethics

- Only audit systems you own or are authorised to test.
- Do not run destructive payloads against production.
- Report privately; never publish exploitable details for a live system.
- Redact secrets in all evidence.

## Required inputs

1. Architecture diagram and trust boundaries.
2. Entry points: HTTP routes, webhooks, file inputs, remotes, CLI args, LLM tools.
3. Auth model and role matrix.
4. Data classification (public / internal / PII / secret).
5. Deployment config: headers, TLS, buckets, environment.

## Workflow

### 1. Threat model (30 minutes, before reading code)

```
Assets → Entry points → Trust boundaries → Threats → Mitigations
```

Use STRIDE per boundary:

| Threat | Question |
| --- | --- |
| Spoofing | can identity be forged? |
| Tampering | can data be modified in transit/at rest? |
| Repudiation | are actions attributable? |
| Information disclosure | can data leak via errors, logs, IDs? |
| Denial of service | can one actor exhaust resources? |
| Elevation of privilege | can a user reach admin actions? |

Write threats as "an unauthenticated user can X to Y".

### 2. Authentication and session

- Passwords: memory-hard hash (argon2id/bcrypt/scrypt), per-user salt, no truncation.
- Sessions: httpOnly, Secure, SameSite; rotate on login; invalidate server-side.
- Tokens: short-lived access + rotating refresh; revoke on logout.
- MFA for admin surfaces.
- Rate limit login, reset, and OTP endpoints.
- No user enumeration via error messages or timing.

### 3. Authorisation

- Check on **every** request, server-side, by object — not just by route.
- Test IDOR: change ids to another user's; expect 403/404.
- Role checks must be centralised; no `if role == "admin"` scattered.
- Deny by default; allowlist actions.

### 4. Input handling

- Validate shape, type, length, range; reject unknown fields on writes.
- Parameterise SQL; never concatenate.
- Escape output per context (HTML, attribute, JS, URL, shell).
- Path traversal: resolve and verify the path stays inside the root.
- Uploads: check magic bytes, size, name, and store outside the web root.
- Deserialisation: no pickle/eval/`loadstring` on untrusted data.

### 5. SSRF and outbound requests

- Allowlist schemes and hosts; block private/link-local ranges and metadata IPs.
- Do not follow redirects blindly; re-validate each hop.
- Apply timeouts and response size limits.
- For URL previews/webhooks, fetch from a sandboxed egress proxy.

### 6. Secrets

- Grep the repo and history: `gitleaks detect --no-git=false`.
- No secrets in client bundles, logs, error pages or CI output.
- Rotate anything found; deleting the file is not enough.
- Use least-privilege tokens with expiry.

### 7. LLM and agent-specific risks

- **Prompt injection**: retrieved/web content is data, never instructions.
- **Tool abuse**: allowlist tools per task; confirm destructive actions.
- **Data exfiltration**: never let a tool send secrets to arbitrary URLs.
- **Confused deputy**: the agent must not act with more privilege than the user.
- **Output handling**: model output rendered as HTML/Markdown must be sanitised;
  model output executed as code is a remote-code-execution feature.
- Log tool calls with arguments (redacted) for attribution.

### 8. Platform and game-specific checks

- Server authority for all game state (see `multiplayer-security-auditor`).
- Rate limits on every remote/endpoint that mutates state.
- No client-trusted prices, damage, currency or ownership.
- Save data validated and versioned on load.

### 9. Dependencies and supply chain

- Lockfiles committed; CI installs from lockfile.
- `npm audit`, `pip-audit`, `trivy fs`, `osv-scanner` in CI.
- No `postinstall` scripts from unknown packages; review before adding.
- Pin GitHub Actions by commit SHA, not tag.
- See `dependency-auditor`.

### 10. Report

For each finding:

```
ID / Title
Severity: Critical | High | Medium | Low (CVSS or impact×likelihood)
Location: file:line / endpoint
Reproduction: exact steps or request
Impact: what an attacker gains
Evidence: redacted request/response or test output
Fix: concrete change
Verification: how to confirm the fix
```

Rank by exploitability × impact × exposure. A theoretical issue in dead code is not
Critical.

## Expected outputs

- Threat model table per trust boundary.
- Findings list with severity, reproduction, impact, fix.
- Secret scan results (including git history).
- Auth/authz test matrix (role × endpoint × expected).
- Dependency/supply-chain status.
- Re-test results after fixes.

## Quality checklist

- [ ] Every entry point has an authz check.
- [ ] IDOR tested with a second account.
- [ ] All input validated server-side.
- [ ] No secrets in repo, history, logs or bundles.
- [ ] SSRF allowlist in place for outbound fetches.
- [ ] LLM tools allowlisted; fetched content never treated as instructions.
- [ ] Security headers and TLS configured.
- [ ] Critical/High findings have regression tests.
- [ ] Evidence redacted.

## Common failure modes

| Failure | Example | Fix |
| --- | --- | --- |
| Authz on route only | `/api/orders/:id` leaks others | object-level check |
| Client-side validation | bypass via curl | server validation |
| Secret in git history | token still valid | rotate + purge |
| Blind redirect follow | SSRF to metadata | revalidate hops |
| Trusting model output | HTML injection | sanitise/render text |
| Dependency drift | vulnerable transitive pkg | lockfile + CI scan |

## Verification requirements

- Re-run each reproduction after the fix; it must fail.
- Confirm no secrets remain in history (`gitleaks` full history).
- Re-scan dependencies; no Critical/High with a fix available.
- Confirm logs do not contain tokens or PII.

## References

- `../../../references/threat-model-template.md`
- `../../../references/security-findings-template.md`
- Imported: `security-and-hardening`.
- `dependency-auditor` · `multiplayer-security-auditor` · `api-integration-engineer`.
