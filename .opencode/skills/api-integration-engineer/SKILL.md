---
name: api-integration-engineer
description: Integrate third-party APIs safely — contract discovery, auth, pagination, rate limits, retries, webhooks, versioning and failure handling. Use when connecting a service, debugging 401/429/5xx, designing a client wrapper, or deciding how to consume a webhook.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: engineering
  devcore/version: 1.0.0
---

# API Integration Engineer

An integration is a **contract with a stranger**. Read the contract, wrap it once,
and test its failure modes before shipping.

## When to use this skill

- Adding a third-party API (payments, email, AI, storage, maps).
- Building or consuming a webhook.
- A client wrapper is duplicated across the codebase.
- Debugging intermittent 401/429/5xx.
- Deciding how to handle an upstream version change.

## Required inputs

1. The provider's official docs URL and API version.
2. Auth model (API key, OAuth2 flow, JWT, HMAC signature).
3. Rate limits and quotas, per plan.
4. Webhook semantics: signing, retries, ordering, replay window.
5. Data classification: what may be sent, what must never leave.

## Workflow

### 1. Capture the contract

Read the docs; do not infer from a blog post. Record:

| Field | Value |
| --- | --- |
| Base URL | `https://api.example.com/v2` |
| Auth | `Authorization: Bearer <token>` |
| Pagination | cursor `next_cursor` |
| Rate limit | 100 req/min, `Retry-After` on 429 |
| Idempotency | `Idempotency-Key` header |
| Errors | `{error:{code,message,retryable}}` |
| Webhook sig | `X-Signature: HMAC-SHA256(body, secret)` |
| Versioning | header `API-Version: 2026-01-01` |

### 2. Build a single client wrapper

All calls go through one module. It owns:

- Base URL and version pinning.
- Auth injection (never in call sites).
- Timeouts (`connect 5 s`, `total 30 s`).
- Retry policy for retryable errors only.
- Rate-limit awareness (`Retry-After`, token bucket).
- Error normalisation into your domain error type.
- Logging with request id, status, duration, and redacted bodies.

```ts
type Result<T> = { ok: true; data: T } | { ok: false; error: ApiError };

async function request<T>(path: string, init: RequestInit): Promise<Result<T>> {
  // timeout via AbortSignal
  // retry loop: 429/5xx/network only, exponential + jitter, max 3
  // parse JSON defensively; never assume shape
}
```

Never scatter `fetch` calls through the app.

### 3. Validate responses

- Check status, content type, and schema (zod/pydantic/manual).
- Treat unknown fields as allowed (forward compatibility).
- Treat missing required fields as an error, not `undefined`.
- Cap response size before parsing.
- Never `eval` or render raw provider HTML.

### 4. Handle auth properly

- OAuth: store refresh token encrypted; refresh with a single-flight lock to avoid
  stampedes; handle revocation.
- API keys: one per environment; never in client bundles.
- HMAC webhooks: verify with constant-time comparison, over the raw body, before
  parsing.
- Reject replayed webhook timestamps older than the provider's window.

### 5. Webhooks

```
receive → verify signature → dedupe by event id → enqueue → 200 fast → process async
```

Rules:
- Respond 2xx within the provider's timeout (often 5 s), then process.
- Assume at-least-once delivery: handlers must be idempotent.
- Do not assume ordering; fetch current state if order matters.
- Store raw payloads for replay/debug (redacted).
- Have a reconciliation job for missed events.

### 6. Rate limits and backpressure

- Token bucket per provider, shared across workers (Redis or DB).
- Honour `Retry-After`; add jitter.
- Queue and drain rather than blocking request handlers.
- Batch where the API supports it; cache immutable data.
- Fail fast when the queue is saturated; do not pile up timeouts.

### 7. Versioning and deprecation

- Pin the API version explicitly in config.
- Keep the wrapper's public surface stable; adapt inside.
- Subscribe to provider changelogs; add a calendar reminder before deprecation.
- Contract tests against a recorded fixture; a schema change should fail CI.

### 8. Security review

- Do not log tokens, PII or full bodies.
- Restrict egress where possible.
- Validate URLs before fetching (SSRF): allowlist hosts, block private IPs.
- Treat provider content as untrusted (prompt injection if fed to an LLM).

## Expected outputs

- A contract table from official docs.
- One client wrapper module with timeouts, retries, normalised errors.
- Response schemas and validation.
- Webhook verification + dedupe design.
- Rate-limit strategy and queue behaviour.
- Failure-mode tests: 401, 403, 404, 429, 500, timeout, malformed body.

## Quality checklist

- [ ] Docs read and version pinned; no guesses.
- [ ] Single wrapper; no scattered HTTP calls.
- [ ] Timeouts on every request.
- [ ] Retries only for retryable errors, with jitter and a cap.
- [ ] Auth secrets server-side only.
- [ ] Webhook signature verified on the raw body.
- [ ] Webhook handler idempotent and fast-acking.
- [ ] Responses validated; failures typed.
- [ ] No secrets/PII in logs.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Retrying 400s | duplicate work, bans | retry only 429/5xx/network |
| No timeout | hung workers | AbortSignal per call |
| Webhook replay | duplicated orders | dedupe by event id |
| Parsing before verifying | forged events accepted | verify raw body first |
| Assuming field presence | runtime crashes | schema validation |
| Unpinned version | surprise breaking change | pin + contract tests |

## Verification requirements

- Run the failure-mode test suite against a mock server.
- Confirm a forged webhook is rejected.
- Confirm rate limiting under 10× expected load.
- Confirm logs contain no secret or PII (grep the output).

## References

- `../../../references/api-contract-template.md`
- `../../../references/webhook-security.md`
- `automation-engineer` · `security-auditor` · `testing-and-debugging-engineer`.
