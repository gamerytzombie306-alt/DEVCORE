---
name: osint-investigator
description: Gather and verify open-source intelligence lawfully - source discovery, attribution discipline, archive checking and a sourced report. Use for due diligence, threat actor research, brand/domain monitoring or CTF OSINT challenges.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: security
  devcore/version: 1.0.0
  devcore/modes: [CYBERSECURITY_DEFENSIVE, DIGITAL_FORENSICS, RESEARCH_AND_ANALYSIS]
---

# OSINT Investigator

OSINT is **collection plus verification plus restraint**. A plausible story is not a
finding. Every claim gets a source, a date and a confidence.

## When to use this skill

- Background research on a company, domain or actor.
- Brand impersonation or phishing infrastructure discovery.
- CTF OSINT challenges (public, intended targets).
- Due diligence before a partnership.
- Threat actor infrastructure clustering.

Not for: investigating private individuals without a lawful basis, doxxing,
harassment, or social engineering (`red-team-engagement` covers authorised SE only).

## Ethical and legal limits

- Only public information, only lawful purposes.
- Do not access private accounts or bypass privacy settings.
- Do not contact the subject as part of a covert pretext unless explicitly authorised.
- Minimise personal data; redact bystanders.
- Do not publish unverified accusations.

## Required inputs

1. The question ("who operates this domain cluster?"), not "find everything".
2. Target identifiers (domain, org, username, hash).
3. Authorization/purpose.
4. Time budget.
5. Reporting audience.

## Workflow

### 1. Define the intelligence question

```
Q: Is example-bank-login.net associated with the real Example Bank?
Indicators that would answer yes: same ASN, same registrar history, shared assets.
Indicators that would answer no: newly registered, hosting on bulletproof ASN.
```

### 2. Collect from primary sources

| Type | Sources |
| --- | --- |
| Domain/IP | WHOIS (with RDAP), DNS (passive: crt.sh, SecurityTrails), reverse DNS, BGP |
| Certificates | crt.sh, Censys, certificate transparency |
| Web | archive.org, Google cache, site search operators |
| Code | GitHub search (code, commits, users), grep.app |
| Company | registry filings, official site, job posts |
| Usernames | public profiles only; check cross-site consistency |
| Media | reverse image search, metadata (EXIF) |
| Threat intel | VirusTotal, MalwareBazaar, URLScan, Shodan labels |

### 3. Pivot systematically

```
domain -> certificate -> other domains in SAN -> same IP -> other domains
       -> favicon hash -> same template
       -> analytics ID -> other sites
```

Record each pivot as an edge: `node --relation--> node (source, date)`.

### 4. Verify

- **Two independent sources** for any attribution.
- Check the **date**: WHOIS privacy changes, domain resale and parked pages mislead.
- **Archives**: verify the page existed when you say it did.
- **Corroborate identity**: a username match is weak; combine avatar hash, writing
  style, linked accounts, timezone, and explicit statements.
- Separate **infrastructure overlap** (may be shared hosting) from **operator overlap**.

### 5. Confidence levels

| Level | Meaning |
| --- | --- |
| Confirmed | two independent primary sources agree |
| Likely | one primary + consistent corroboration |
| Possible | single indicator |
| Unverified | hypothesis only |

State the weakest link for each conclusion.

### 6. Document

```
Question
Method (queries, tools, dates)
Timeline
Entities (with confidence)
Evidence table: claim | source URL | archived copy | date | confidence
Alternatives considered and why rejected
Data handling (what personal data, why kept)
```

## Expected outputs

- A scoped intelligence question.
- Entity graph of nodes and relationships with sources.
- Evidence table with dates, archived links and confidence.
- Timeline of events.
- A report that separates fact from inference.

## Quality checklist

- [ ] Every claim has a primary source and date.
- [ ] Archived copies saved for volatile pages.
- [ ] Attribution uses multiple indicators.
- [ ] Personal data minimised and redacted.
- [ ] Confidence level stated per conclusion.
- [ ] Alternative explanations considered.
- [ ] No private access or bypass used.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Username = identity | wrong attribution | multiple indicators |
| Ignoring dates | stale WHOIS | check registration/update dates |
| Shared hosting = same actor | false link | weigh infrastructure type |
| Screenshot without archive | evidence evaporates | archive.org copy |
| Doxxing bystanders | harm | redact, minimise |

## Verification requirements

- Re-check each link before publishing; even a week later pages vanish.
- Have a second analyst challenge the weakest attribution.
- Confirm no private data was used.

## References

- `../../../references/osint-evidence-table.md`
- Imported: `osint-recon` (briiirussell/cybersecurity-skills, MIT), `osint`
  (kekurttel/pentest-skills, MIT).
- `threat-intel-analyst`, `authorized-engagement-operator`.
