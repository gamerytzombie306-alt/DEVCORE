---
name: automation-engineer
description: Build reliable automations — CI/CD, scheduled jobs, webhooks, n8n/Make/Zapier-style flows and shell pipelines — with idempotency, retries, observability and secret handling. Use when a manual process should run itself, or an existing automation silently fails.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: automation
  devcore/version: 1.0.0
---

# Automation Engineer

An automation is production software. It needs an owner, a failure path, and a way
to prove it ran.

## When to use this skill

- A repeated manual task (deploy, report, sync, backup, publish) should be automated.
- Building a CI pipeline, cron job or webhook handler.
- An existing automation "works sometimes".
- Connecting SaaS tools (n8n, Make, Zapier, GitHub Actions).
- Designing a scheduled agent run.

## Required inputs

1. The manual process, step by step, including exceptions.
2. Trigger (schedule, webhook, commit, manual) and expected frequency.
3. Systems involved, with auth method and rate limits.
4. Failure impact: what breaks and who notices.
5. Secrets available (names only; never paste values into the design doc).

## Workflow

### 1. Write the process as a state machine

```
trigger → fetch → transform → validate → act → record → notify?
```

Every arrow can fail. For each state record: input, output, timeout, retry policy,
and what happens on permanent failure.

### 2. Make it idempotent

- Every action keyed by a deterministic id (`invoice:2026-12:acme`).
- Check-before-write: "does this already exist?"
- Upserts instead of inserts.
- Deduplicate webhooks by event id.
- If an action cannot be idempotent (email, payment), record that it was sent
  before sending, and make the retry path a human decision.

### 3. Handle failure explicitly

| Failure | Policy |
| --- | --- |
| Transient (429, 5xx, timeout) | retry 3–5× exponential backoff + jitter |
| Auth (401/403) | stop, alert owner, do not retry |
| Validation (400) | stop, quarantine payload, alert |
| Partial success | checkpoint completed items; resume |
| Permanent (404 gone) | mark skipped with reason |

Never retry non-idempotent actions blindly.

### 4. Secrets

- Read from env/secret store at runtime; never commit.
- Least privilege: separate tokens per automation.
- Rotate on a schedule; record owner and expiry.
- Redact in logs: log `token=***` and the last 4 chars only.
- Never echo secrets in CI (`set -x` off around secret use).

### 5. Observability

Emit one structured log line per step:

```json
{"run":"2026-12-10T09:00Z","step":"sync","status":"ok","items":42,"ms":1830}
```

Plus:
- A heartbeat: "last successful run" visible somewhere.
- Alert on: no success in 2× the interval, error rate > threshold, duration > 3× p50.
- A dead-letter store for failed payloads.

Silent failure is the default failure mode of cron. Assume it will happen.

### 6. Test it

- Dry-run mode: log intended actions, change nothing.
- Fixture payloads: valid, malformed, duplicate, rate-limited, auth-failed.
- Run twice in a row: second run must be a no-op.
- Simulate a crash mid-run: resume without duplicates.
- Time-travel the clock for schedules (monthly, DST, leap day).

### 7. Document the runbook

```
Name: nightly-report
Owner: @team
Schedule: 02:00 UTC daily
Trigger: cron
What it does: ...
How to run manually: ...
How to pause: ...
Common failures: 401 token expired → rotate TOKEN_REPORT
Data written: reports/YYYY-MM-DD.json
```

## Expected outputs

- Process state machine with failure policies.
- Idempotency key scheme.
- Secret inventory (names, owner, rotation).
- Logging/heartbeat/alert design.
- Test matrix results including double-run and crash-resume.
- Runbook and pause procedure.

## Quality checklist

- [ ] Every step has a timeout and a retry policy.
- [ ] Actions are idempotent or protected by a sent-marker.
- [ ] Secrets come from the environment and are redacted in logs.
- [ ] A missed run triggers an alert.
- [ ] Dry-run mode exists.
- [ ] Double execution produces no duplicates.
- [ ] Failed payloads are quarantined, not dropped.
- [ ] Runbook names an owner and a pause switch.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Silent cron death | nothing happens for weeks | heartbeat alert |
| Duplicate sends | spam on retry | idempotency key |
| Secret in logs | credential leak | redaction + rotation |
| No timeout | hung job blocks queue | per-step timeouts |
| Retry storms | provider ban | backoff + jitter + cap |
| Timezone drift | wrong-day reports | UTC + DST test |

## Verification requirements

- Trigger a real run in staging; inspect logs and side effects.
- Force each failure class; confirm the documented behaviour.
- Confirm alert delivery to the actual on-call channel.
- Confirm the pause switch stops execution immediately.

## References

- `../../../references/automation-runbook-template.md`
- `../../../references/idempotency-patterns.md`
- Tools catalogued (not bundled): n8n, Activepieces, LangGraph, CrewAI, AutoGen,
  OpenHands, Dify — see `SOURCE_CATALOG.md`.
- `agent-workflow-designer` · `api-integration-engineer` · `security-auditor`.
