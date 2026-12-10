---
name: threat-intel-analyst
description: Turn threat intelligence into decisions - source grading, IOC enrichment, actor and campaign tracking, ATT&CK mapping, and detection priorities. Use when triaging an alert, assessing a malware family, or briefing a team on an active campaign.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: security
  devcore/version: 1.0.0
  devcore/modes: [CYBERSECURITY_DEFENSIVE, DIGITAL_FORENSICS]
---

# Threat Intelligence Analyst

Intelligence is **actionable when it changes a decision**: block, hunt, patch,
prioritise or ignore. A feed of IOCs without context is noise.

## When to use this skill

- An alert needs context before escalation.
- A new malware family or campaign appears in your sector.
- Building detection priorities from external reporting.
- Assessing whether a vendor advisory affects you.
- Writing a daily/weekly threat brief.

## Required inputs

1. The question or alert to resolve.
2. Sources: vendor reports, CERT advisories, OSINT, malware samples, internal telemetry.
3. Your asset inventory and software versions.
4. Existing detections and their coverage.
5. Timebox (usually hours, not days).

## Workflow

### 1. Ask a decision question

Bad: "research CVE-2026-0000 (example)". Good: "Are we exposed to CVE-2026-0000 (example), and if so
what do we block or patch today?"

### 2. Grade sources

| Grade | Meaning | Example |
| --- | --- | --- |
| A1 | primary, reliable, recent | vendor advisory with patch and PoC details |
| B2 | credible secondary | well-known research blog |
| C3 | unverified | social post with a screenshot |
| D | low quality | scraped aggregator, anonymous leak |

Never escalate on C3/D alone. Corroborate with A/B sources.

### 3. Enrich IOCs

For each hash/domain/IP:
- Reputation (VirusTotal, MalwareBazaar, AbuseIPDB) - record date.
- Passive DNS and WHOIS age.
- Relationship to known families.
- Whether it is shared infrastructure (cloud IPs are almost always shared).

IOC confidence: hash > unique domain > file path > IP > generic string.

### 4. Map to ATT&CK

For a campaign: initial access, execution, persistence, privilege escalation,
defence evasion, credential access, discovery, lateral movement, collection,
C2, exfiltration, impact. Each technique gets evidence and the detection
opportunity.

### 5. Assess relevance to you

```
exposed = product_used AND version_vulnerable AND internet_reachable AND exploit_available
impact  = data_sensitivity x business_criticality
priority = exposed x impact x activity_level
```

If not exposed, say so and close. Do not forward panic.

### 6. Derive actions

| Action | Example |
| --- | --- |
| Block | domain/IP/hash in EDR/network |
| Hunt | query for process tree or registry key |
| Patch | upgrade version X to Y |
| Harden | disable service, rotate keys |
| Detect | new Sigma/YARA rule |
| Ignore | no exposure; document why |

Each action has an owner, a priority and a way to verify it worked.

### 7. Write the brief

```
Bottom line (1-3 sentences)
What is happening (actor, campaign, capabilities)
Why it matters to us (exposure)
What we are doing (actions, owners)
What we are watching
Confidence and sources
```

### 8. Track over time

Keep an actor/campaign file: aliases, malware families, TTPs, IOCs (with expiry),
and what has changed since the last update. Intelligence decays fast.

## Expected outputs

- A graded source list with dates.
- Enriched IOCs with confidence.
- ATT&CK mapping with evidence.
- An exposure assessment.
- Prioritised actions with owners.
- A brief with a bottom line.

## Quality checklist

- [ ] Every claim has a source and a confidence.
- [ ] Sources graded; no C/D-only escalation.
- [ ] IOCs marked as shared infrastructure where relevant.
- [ ] Exposure assessed against actual assets.
- [ ] Actions are specific and owned.
- [ ] Uncertainty is explicit.
- [ ] No attribution beyond the evidence.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Attribution without evidence | reputational harm | state confidence, actor "as reported by X" |
| Blocking a shared cloud IP | collateral damage | prefer domains/hashes |
| Panic brief | wasted response | exposure first |
| Stale IOCs | false positives | expiry dates |
| Ignoring internal telemetry | blind | hunt before briefing |

## Verification requirements

- Confirm exposure claims against the asset inventory, not the vendor's "who is affected".
- Test new detections against benign data.
- Re-check sources before sending the brief.

## References

- `../../../references/threat-brief-template.md`
- Imported: `threat-hunting`, `siem-detection`, `soc-operations`,
  `ai-risk-management` (briiirussell/cybersecurity-skills, MIT).
- `incident-response-commander`, `osint-investigator`.
