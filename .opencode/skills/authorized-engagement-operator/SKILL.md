---
name: authorized-engagement-operator
description: Run a security engagement legally and safely - scope, rules of engagement, authorization evidence, testing guardrails, evidence handling and reporting. Use before any pentest, red-team exercise, bug bounty or lab, or when a task involves scanning or attacking a system.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: security
  devcore/version: 1.0.0
  devcore/modes: [AUTHORIZED_PENTEST, CYBERSECURITY_DEFENSIVE, CTF_LAB]
---

# Authorized Engagement Operator

**No authorization, no testing.** This skill is the gate that every offensive security
task passes through. It produces a scope record and a stop condition before any
tool runs.

## When to use this skill

- Before any port scan, fuzzing, exploitation, credential testing or wireless capture.
- Starting a bug-bounty session, CTF, lab or client engagement.
- A request names a real domain, IP, network or person without saying who owns it.
- Reviewing a security report for scope compliance.

Not for: reading your own source code for bugs (`security-auditor`), or defensive log
analysis (`incident-response-commander`).

## The authorization gate

Answer all of these in writing before testing:

1. **Target** - exact domains, IP ranges, apps, accounts, wireless SSIDs/BSSIDs.
2. **Owner** - who controls the target, and how you know (you own it, written
   permission, public bounty scope page, CTF rules, lab environment).
3. **Evidence** - the document or URL that grants permission, with a date and the
   permitted activities.
4. **Window** - start/end time, timezone, blackout periods.
5. **Constraints** - no DoS, no social engineering, no data exfiltration, no
   production data access, rate limits.
6. **Contacts** - who to call on a finding or outage.
7. **Stop condition** - what makes you halt immediately.

If any answer is unknown, stop and ask. "It's probably fine" is not authorization.

## Required inputs

1. The engagement document, bounty scope page, CTF rules, or ownership proof.
2. Target list with identifiers.
3. Allowed techniques and prohibited techniques.
4. Test accounts and where their credentials live (never in the prompt).
5. Reporting channel and severity expectations.

## Workflow

### 1. Write the scope record

```yaml
engagement: example-webapp-2026-12
owner: Example Inc
authorization: signed SOW dated 2026-12-01 (stored offline)
targets:
  in_scope: [app.example.com, api.example.com]
  out_of_scope: [admin.example.com, third-party payment pages]
window: 2026-12-10T09:00Z .. 2026-12-12T18:00Z
allowed: [auth testing, IDOR, injection, business logic]
prohibited: [DoS, phishing, physical, data exfiltration]
rate_limit: 20 req/s
contacts: security@example.com
stop_if: [production outage, real customer data exposed, credential found]
```

### 2. Verify the target resolves to the in-scope asset

A domain can point at a shared CDN or a third party. Resolve, then confirm the
resulting IP/host belongs to the authorised asset (ASN, certificate, or owner
confirmation). Scanning `*.cdn-provider.net` because a domain points there is
out of scope.

### 3. Use test accounts and test data only

- Create dedicated accounts; never use a real customer's.
- Stop if you encounter real PII; record where and how much, delete local copies,
  and notify the contact.
- Do not download production databases, even if reachable.

### 4. Constrain your tools

```bash
# example: rate-limited, scoped scanning
nmap -sT -Pn --max-rate 50 -p 80,443 app.example.com
```
- No aggressive timing templates (`-T4/-T5`) against someone else's network.
- No automated exploit frameworks against production without explicit approval.
- Log every command with a timestamp; the log is part of the evidence.

### 5. Handle evidence safely

- Store findings under `engagements/<id>/evidence/`, with hashes.
- Redact secrets, tokens, personal data in notes shared with the client.
- Encrypt at rest if the evidence includes sensitive data.
- Delete after the retention period stated in the engagement.

### 6. Stop correctly

Stop immediately when:
- You reach real customer data.
- The target becomes unavailable.
- You find a critical, exploitable issue that could harm users - notify first,
  do not continue exploiting.
- You are no longer sure the target is in scope.

### 7. Report

```
Summary (risk, 3 bullets)
Findings (severity, evidence, impact, reproduction, fix)
Scope compliance (what was tested, what was not)
Data handling (what was accessed, where evidence is stored)
Retest plan
```

## Expected outputs

- A signed-off scope record (YAML or table).
- A command/evidence log with timestamps.
- Findings with reproduction and impact.
- A scope-compliance statement.
- Data-handling statement.

## Quality checklist

- [ ] Written authorization exists for every target.
- [ ] Out-of-scope assets identified and avoided.
- [ ] Test accounts used; no real user data accessed.
- [ ] Rate limits and prohibited techniques respected.
- [ ] Every command logged.
- [ ] Evidence redacted and hashed.
- [ ] Stop conditions known by everyone involved.
- [ ] Report separates confirmed from suspected.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Scope by domain only | tests a shared CDN | verify ownership of resolved host |
| Using "the company" as owner | wrong subsidiary authorised | name the legal entity |
| Aggressive scan | outage, breach of contract | rate limit, coordinate window |
| Copying customer data | legal incident | stop, delete, notify |
| Keeping findings forever | data-protection risk | retention policy |
| Exploiting before reporting critical | user harm | notify, pause |

## Verification requirements

- Re-read the authorization document before the first command.
- Confirm each target against the scope list programmatically where possible.
- Confirm logs exist for the whole session.
- Confirm no prohibited technique appears in the log.

## References

- `../../../references/authorization-checklist.md`
- Related: `web-pentest`, `recon`, `wireless-security-lab`, `bug-bounty`,
  `ctf-coach`, `security-auditor`.
