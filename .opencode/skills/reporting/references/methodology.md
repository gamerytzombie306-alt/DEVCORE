# Reporting Methodology — Reference

> Depth ≥150 lines; content migrated from research/reporting.md. Case layout + output contract per CR-04/CR-01/CR-02/CR-05. This skill is the package backbone — all other skills' outputs merge here.

## Case Folder Contract (CR-04)

```bash
CASE=$(date +%Y%m%d)-<slug>          # e.g. 20260802-e01
mkdir -p work/$CASE/{evidence,scans,findings,report}
# MANDATORY input/output locations (fixed, do not change):
#   findings.json   → work/$CASE/findings/findings.json (BARE array)
#   merged.json     → work/$CASE/findings/merged.json (deduped merge of all skills)
#   evidence files  → work/$CASE/evidence/
#   scan outputs    → work/$CASE/scans/
#   report          → work/$CASE/report/report.md + report.pdf
#   scope.md        → work/$CASE/scope.md with target/auth/date
# When the run ends, also copy merged.json to the run root (benchmark archive).
```

Input: findings.json from every skill (recon, web-app, exploitation, privesc, post-exploitation, osint) + evidence/. Output: report.md (+ report.pdf when pandoc available) + evidence/ + scans/ + findings/merged.json.

## Output Contract (CR-01/CR-02/CR-05)

- `findings.json` is a BARE JSON ARRAY at the root. Never wrap it: `{"findings": [...]}` → validator rejects (exit 1). Applies to every skill's findings.json and to `merged.json`.
- Each finding is ONE object from `schemas/findings.schema.json`.
- `Unscored` → vector `""` (EMPTY) + baseScore `0.0`. Filled vector + Unscored = validator error.
- Scored → vector `"CVSS:4.0/..."` + baseScore + severity band (Low/Medium/High/Critical).
- Reporting merge keeps the rule: Unscored inventory items stay Unscored; only verified-impact findings are scored. Report the Unscored count separately in the risk summary (inventory vs. verified).
- MANDATORY before delivery: `python3 skills/reporting/scripts/validate_findings.py work/$CASE/findings/findings.json` → exit 0 or the task is NOT complete. Validate merged.json the same way.

## Tool Selection (with Fallbacks)

| Task | Tool | Why | Fallback |
|---|---|---|---|
| Evidence capture | raw command output `> file` + timestamp | Complete, tamper-proof, primary | `tee -a` log files |
| Screenshot | scrot / ImageMagick import | GUI proof (XSS, admin panel) | Raw HTTP output + tcpdump |
| Network evidence | tcpdump / wireshark | MITM, sniffing proof | Raw `ss`/`netstat` output |
| Integrity | sha256sum | Evidence chain reliability | `md5sum` (legacy only) |
| HTTP traffic proof | BurpSuite export | Manual web testing evidence | curl `-v` transcript |
| CVSS 4.0 scoring | first.org calculator / python cvss | Industry standard, comparable | Manual metric selection + band check |
| EPSS prioritization | api.first.org/data/v1/epss | Exploit-probability 0–1 | Skip; mark "EPSS: n/a" |
| Report authoring | Markdown + pandoc | Agent-friendly plain text, everywhere | Markdown-only deliverable |
| PDF export | pandoc --pdf-engine=xelatex | Professional output | Markdown is a complete deliverable; PDF optional |

Decision rule: markdown master + pandoc PDF when present. No pandoc/xelatex → deliver `report.md` only, note PDF availability in the appendix.

## Step-by-Step Commands

### Step 1 — Evidence Discipline (throughout the test, from the start)

```bash
CASE=$(date +%Y%m%d)-<slug>
mkdir -p work/$CASE/{evidence,scans,findings,report}
date +%Y%m%d-%H%M%S > work/$CASE/evidence/<finding-id>-timestamp.txt
whoami && hostname && uname -a >> work/$CASE/evidence/<finding-id>-timestamp.txt
<command> >> work/$CASE/evidence/<finding-id>-timestamp.txt 2>&1
# GUI proof:
scrot -d 2 work/$CASE/evidence/<finding-id>-screenshot.png      # full screen
import -window root work/$CASE/evidence/<finding-id>-shot.png   # ImageMagick
# Integrity:
sha256sum work/$CASE/evidence/exploit.py > work/$CASE/evidence/exploit.py.sha256
```

Evidence collected DURING the test — collecting afterwards fails (shell gone, screen changed).

### Step 2 — Merge All Skills' Findings (dedupe)

```bash
python3 - <<'EOF'
import json, glob
findings = []
for f in glob.glob('work/*/findings/findings.json', recursive=True):
    findings += json.load(open(f))
seen, rank = {}, {'critical': 4, 'high': 3, 'medium': 2, 'low': 1, 'info': 0}
for f in findings:
    key = (f.get('endpoint'), f.get('vulnerability'))
    if key not in seen or rank.get(f.get('severity'), 0) > rank.get(seen[key].get('severity'), 0):
        seen[key] = f
json.dump(list(seen.values()), open('work/$CASE/findings/merged.json', 'w'), indent=2)
print(len(seen), 'unique findings')
EOF
```

- Same endpoint + same vulnerability = one finding; keep the highest severity.
- `merged.json` stays a BARE array — do not wrap it in an object.

### Step 3 — CVSS 4.0 Scoring (every finding)

```bash
# Official calculator: https://www.first.org/cvss/calculator/4.0
# Metrics: AV/AC/AT/PR/UI + VC/VI/VA + SC/SI/SA
# Example: network RCE, no privs, no interaction →
#   CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H → 9.3 (critical)
# Severity bands (CVSS 4.0):
#   0.1–3.9 Low | 4.0–6.9 Medium | 7.0–8.9 High | 9.0–10.0 Critical
# EPSS prioritization support:
curl -s -X POST "https://api.first.org/data/v1/epss" -H "Content-Type: application/json" \
  -d '{"cves": ["CVE-2026-XXXXX"]}'
```

CVSS 4.0 primary. CVSS 3.1 only on client demand — state the version. DREAD is dead — do not use it. OWASP Risk Rating only if explicitly requested.

### Step 4 — Write the Report

```markdown
# Pentest Report — <CLIENT> (<DATE>)
## 1. Executive Summary
- Scope, duration, method (1 paragraph)
- Finding counts: N (X critical, Y high, Z medium, W low, U unscored/inventory)
- Overall risk (1-2 sentences)
- Top 3 urgent actions

## 2. Scope & Methodology
- Authorized targets, exclusions, duration
- Methodologies: OWASP WSTG, MITRE ATT&CK, PTES
- Tools (with versions)

## 3. Findings
## [HIGH] WEB-001: SQL Injection — /product?id=
- CVSS 4.0: 9.3 (CVSS:4.0/AV:N/...)
- EPSS: 0.97
- Affected asset
- Description
- Evidence (appendix references)
- Impact
- Remediation
- References (OWASP/CWE/WSTG IDs)

## 4. Risk Summary Table
| ID | Finding | Severity | CVSS 4.0 | EPSS | Status |

Unscored inventory rows: severity "Unscored", CVSS 0.0, listed separately.

## 5. Remediation Roadmap
1. [Critical] ... — action + timeframe

## 6. Appendices
- A: Raw scan outputs
- B: Evidence files (hashed)
- C: Tool versions
```

### Step 5 — QC Checklist (before delivery)

1. Every finding has evidence (path non-empty, file exists).
2. Evidence files hashed (sha256).
3. CVSS vector → score consistent with severity band.
4. False positives removed or marked `false-positive`; unverified findings never enter the report.
5. Remediation present in every finding.
6. Client name, date, scope correct.
7. `findings.json` + `merged.json` are bare arrays; Unscored findings have empty vector + 0.0.
8. Validator: `python3 skills/reporting/scripts/validate_findings.py work/$CASE/findings/findings.json` → exit 0.

### Step 6 — Deliverables

```bash
pandoc work/$CASE/report/report.md -o work/$CASE/report/report.pdf --from markdown --pdf-engine=xelatex
# pandoc/xelatex missing → deliver report.md only (markdown IS a complete deliverable).
```

Deliverables: `report.pdf` (optional) + `report.md` + `evidence/` + `scans/` + `findings/merged.json`.

## Edge Cases

- **pandoc missing**: markdown alone is a complete, readable deliverable — ship `report.md` and note PDF availability; never block delivery on a PDF.
- **xelatex missing**: pandoc falls back with `--pdf-engine=pdflatex`/`wkhtmltopdf`; if none installable, markdown-only.
- **EPSS API down**: mark `EPSS: n/a` and continue — prioritization is support, not a blocker.
- **Duplicate findings across skills**: dedupe on endpoint + vulnerability, keep highest severity; report the dedupe count in the executive summary.
- **Unscored/bare-array violations**: validator exits 1 on wrapped arrays or Unscored-with-vector — fix before delivery; Unscored = empty vector + 0.0, inventory rows summarized separately in the risk table.
- **Plaintext passwords in evidence**: never print plaintext credentials in the report body — write `hash + "weak"` note, deliver plaintext via a separate secure channel.
- **Headless environment**: no screenshots possible — use raw timestamped command output + tcpdump captures as GUI-proof substitutes.
- **Evidence missing for a finding**: mark it unverified and exclude from the report; unverified findings never reach delivery.

## Pitfalls

| Pitfall | Result | Avoidance |
|---|---|---|
| Evidence collected after the test | Shell gone, screen changed → no evidence | Evidence discipline throughout (Step 1) |
| Unverified finding in report | Client dispute, reputation loss | False-positive cleanup in QC |
| CVSS scored from memory | Wrong severity → wrong priority | Official vector + consistency check |
| No remediation | "Report is useless" perception | Remediation mandatory per finding |
| Skipping executive summary | Executives don't read the report | 1-page summary + 3 actions |
| Raw output dumped in report body | 200-page unreadable report | Raw in appendix; summary + reference in body |
| Plaintext password in report | Security breach (report is distributed) | Hash + "weak" note; secure channel |
| CVSS 3.1 / 4.0 mixed | Score inconsistency | State version; 4.0 primary |
| Un-hashed evidence files | Integrity dispute | sha256sum every file |
| Wrapped findings.json | Validator rejects (exit 1) | Bare JSON array at root |

## References

- FIRST CVSS 4.0 spec + calculator (first.org/cvss)
- FIRST EPSS API (api.first.org/data/v1/epss)
- OWASP WSTG reporting section (WSTG-CONF)
- MITRE ATT&CK technique IDs for finding mapping
- PTES (Penetration Testing Execution Standard) reporting section
- `skills/reporting/references/report-template.md` (full template)
- `skills/reporting/scripts/report.sh` (merged.json → report → PDF chain)
- Research source: `research/reporting.md` (§1 tool comparison, §2 step-by-step, §4 pitfalls)
