# Webhook Security

## Verification
```ts
const raw = await readRawBody(req);           // bytes, before JSON.parse
const expected = hmacSha256(raw, secret);     // hex or base64 per docs
const given = req.headers["x-signature"];
if (!timingSafeEqual(expected, given)) return res.status(401).end();
```

Rules:
- Verify the **raw body**, not a re-serialised object.
- Constant-time comparison.
- Reject timestamps outside the provider's tolerance window.
- Use a per-environment secret; rotate on schedule.

## Processing
```
receive -> verify -> dedupe(event_id) -> enqueue -> 200 -> async handler
```
- Acknowledge fast (within the provider's timeout, often 5 s).
- Assume at-least-once: handlers must be idempotent.
- Do not assume ordering; fetch current state when order matters.
- Store the raw payload (redacted) for replay and debugging.
- Have a reconciliation job for missed events.

## SSRF and outbound
- Allowlist schemes and hosts for any URL taken from a payload.
- Block private, loopback, link-local, and metadata addresses.
- Re-validate after each redirect; cap redirects.
- Timeouts and response-size caps.

## Failure handling
| Case | Action |
| --- | --- |
| Invalid signature | 401, log source IP, do not process |
| Duplicate event | 200 immediately, skip |
| Handler error | 500 so the provider retries, or enqueue |
| Poison payload | 200, quarantine, alert |
