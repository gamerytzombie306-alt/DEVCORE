# Idempotency Patterns

## Key design
```
key = <entity>:<operation>:<natural-id>
e.g. invoice:send:2026-12:acme
```
Must be deterministic across retries, and unique per intended effect.

## Patterns
| Pattern | Use | Implementation |
| --- | --- | --- |
| Upsert | last-write-wins state | unique key + ON CONFLICT |
| Dedupe table | side effects (email, charge) | insert key, unique constraint |
| State machine | multi-step flows | only allowed transitions |
| Check-then-act | external APIs | read state, then write |
| Idempotency header | provider supports it | send stable key |
| Outbox | reliable publish | write event in same tx |

## Non-idempotent actions
Email, SMS, payments, physical shipments, webhooks to third parties.

For these:
1. Record intent with the key **before** the action.
2. Mark `sent` immediately after.
3. On retry, if `sent`, skip; if `pending` and older than N minutes, require a
   human decision.

## Anti-patterns
- Retrying a POST without a key.
- Using a random uuid per attempt.
- Treating a timeout as failure when the server may have succeeded.
- Deduping in memory only (lost on restart).

## Test
Run the handler twice with the same key: exactly one effect.
Kill the process between intent and confirmation: state is recoverable, no duplicate.
