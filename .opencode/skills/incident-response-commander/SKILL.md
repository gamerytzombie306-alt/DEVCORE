---
name: incident-response-commander
description: Lead a security incident from detection to closure - triage, containment, eradication, recovery, communication and a blameless postmortem. Use when a breach, malware, account takeover or data exposure is suspected.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: security
  devcore/version: 1.0.0
  devcore/modes: [CYBERSECURITY_DEFENSIVE, DIGITAL_FORENSICS]
---

# Incident Response Commander

The commander's job is **decisions under uncertainty**: contain without destroying
evidence, communicate without speculating, and restore without re-infection.

## When to use this skill

- Credentials leaked, account takeover, malware on a host.
- A customer-data exposure is suspected.
- Production behaves abnormally (ransomware, cryptomining, exfiltration).
- Practising with a tabletop exercise.

Not for: purely proactive risk work, or evidence analysis in depth
(`digital-forensics-investigator`).

## Required inputs

1. The first signal (alert, report, log anomaly).
2. Known affected systems and their criticality.
3. Contact tree: engineering owner, legal, comms, DPO, executive.
4. Access to logs, EDR, identity provider, backups.
5. Regulatory obligations (GDPR 72h, PCI, sector rules) and who owns them.

## Severity model

| Sev | Example | Response |
| --- | --- | --- |
| S1 | active data exfiltration, ransomware, admin takeover | all-hands, exec brief, 24/7 |
| S2 | one host compromised, limited data access | team, hourly updates |
| S3 | phishing report, no click, low-risk malware | triage, business hours |
| S4 | policy violation, scanner noise | backlog |

Declare severity within 15 minutes, revise as facts change.

## Workflow

### 1. Triage (first 15-30 min)

- What is the signal, when, what asset, how confident?
- Is there evidence of active attacker presence?
- What data could be affected?
- Declare severity and open an incident channel with a log.

```markdown
# INC-2026-0412
Detected: 2026-12-10T09:14Z (EDR alert)
Declared: S2 by <name> at 09:20Z
Affected: build-server-3
Summary: unknown process with outbound C2 attempt
```

### 2. Preserve evidence before changing anything

- Snapshot disk/memory of affected hosts.
- Export logs and identity events to a separate store.
- Note the attacker's presence; do not tip them off with obvious actions if they
  are active and you can observe safely.

### 3. Contain

Choose the least disruptive effective action:

| Action | Effect | When |
| --- | --- | --- |
| Network isolate host | stops C2, preserves disk | default |
| Disable account / revoke sessions | stops identity abuse | account takeover |
| Rotate credentials/keys | stops persistence | secret exposure |
| Block IOC at edge | stops spread | known C2 |
| Shut down service | last resort | active destruction |

Keep the host powered on for memory capture if possible; isolate at the network level.

### 4. Eradicate

- Identify entry vector and all persistence.
- Rebuild compromised hosts from a trusted image; do not "clean" a root-level compromise.
- Reset credentials from a clean device.
- Patch the vulnerability used.

### 5. Recover

- Restore from known-good backups; verify integrity before restoration.
- Reintroduce in stages with heightened monitoring.
- Confirm no re-infection before resuming normal service.

### 6. Communicate

| Audience | Content | Cadence |
| --- | --- | --- |
| Responders | facts, tasks, blockers | continuous |
| Executives | impact, confidence, decisions needed | 2-4h |
| Affected users | what happened, what to do | when confirmed |
| Regulator / legal | per obligation | per statute |
| Public | only via comms, if needed | when approved |

Write facts as: **known / unknown / assumed**. Never speculate publicly.

### 7. Close

Incident closed when: containment confirmed, no active attacker, systems restored, evidence preserved, and actions assigned.

### 8. Blameless postmortem (within 5 days)

```
Timeline (UTC)
What happened (root cause and contributing factors)
Impact (users, data, duration, cost)
What went well / what hurt
Detection: MTTD, Response: MTTR
Action items (owner, date, priority) - must include a control, not a wish
```

## Expected outputs

- Severity declaration and incident log.
- Preserved evidence with hashes.
- Containment/eradication/recovery actions with timestamps.
- Communications log.
- Postmortem with owned action items.

## Quality checklist

- [ ] Severity declared and revised.
- [ ] Evidence preserved before changes.
- [ ] Containment stops spread without destroying evidence.
- [ ] All persistence removed or host rebuilt.
- [ ] Credentials rotated from a clean device.
- [ ] Backups verified before restore.
- [ ] Legal/regulatory owner notified.
- [ ] Postmortem has actionable, owned items.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Reboot before memory capture | lost evidence | capture first |
| Cleaning a rooted host | attacker returns | rebuild |
| Rotating creds from the infected host | creds re-stolen | clean device |
| Premature public statement | panic, legal risk | confirmed facts only |
| Blame in postmortem | hidden causes | blameless, systemic |
| Action items that are wishes | no improvement | control + owner + date |

## Verification requirements

- Confirm no attacker activity for N days before closing.
- Confirm backups restore cleanly.
- Confirm each postmortem action item is tracked.
- Re-test the detection that missed the attack.

## References

- `../../../references/incident-log-template.md`
- Imported: `incident-triage`, `breach-patterns`, `soc-operations`,
  `siem-detection` (briiirussell/cybersecurity-skills, MIT).
- `digital-forensics-investigator`, `threat-intel-analyst`.
