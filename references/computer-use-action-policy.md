# Computer-Use Action Policy

## Allowed
- click, type (non-sensitive), scroll, key, screenshot, read accessibility tree.

## Forbidden
- shell on the host, file deletion, purchase confirmation, entering credentials,
  CAPTCHA solving, disabling security settings, sending money.

## Approval required
- submit_form, send_message, delete, publish, accept terms, install software.

## Sandbox
- VM or container, snapshot before the run.
- No personal accounts, no real payment method.
- Provisioned test credentials only.

## Loop
```
screenshot -> describe state -> one action -> verify change -> next
```
- One action per step.
- Re-observe after every action; never click from a stale screenshot.
- Max 2 retries per step, max 40 steps per task, max wall clock.

## Danger detector
```python
DANGER = ["buy", "purchase", "delete", "remove", "confirm payment",
          "allow access", "install", "run as administrator"]
CREDENTIAL = ["password", "seed phrase", "api key", "one-time code"]
def needs_approval(action): return any(w in action.text.lower() for w in DANGER)
def refuse(action): return any(w in action.text.lower() for w in CREDENTIAL)
```

## Handoff
Pause with a screenshot and one question. Do not continue until answered.

## Recovery
| Failure | Action |
| --- | --- |
| app not open | open, verify title |
| wrong page | back / refresh |
| element missing | scroll once, then ask |
| unexpected dialog | screenshot, dismiss safely or ask |
| captcha | stop and hand off |
| no effect | retry once, then ask |

## Audit log
Every run records: task, environment hash, action list (coords, target, time,
screenshot hash), approvals, outcome. Required to explain a mistake.
