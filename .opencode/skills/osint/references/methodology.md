# OSINT Methodology — Reference

> Depth ≥150 lines; content migrated from research/osint.md. Case layout + output contract per CR-04/CR-01/CR-02/CR-05. OSINT is PASSIVE — no request reaches the target; active verification belongs to recon.

## Case Folder Contract (CR-04)

```bash
CASE=$(date +%Y%m%d)-<slug>          # e.g. 20260802-e01
mkdir -p work/$CASE/{evidence,scans,findings,report}
# MANDATORY output locations (fixed, do not change):
#   findings.json   → work/$CASE/findings/findings.json
#   evidence files  → work/$CASE/evidence/
#   osint output    → work/$CASE/osint/ (subdomains, ips, shodan, wayback, emails)
#   scope.md        → work/$CASE/scope.md with:
#     target: <DOMAIN_OR_IP>
#     auth: status: granted | basis: <signed scope / bug bounty / own lab> | evidence_of_auth: <file>
#     privacy_note: "public info only" | date: YYYYMMDD
# When the run ends, also copy findings.json to the run root (benchmark archive).
```

OSINT is passive but still bounded: collect only public info; note privacy constraints (KVKK/GDPR) and minimum-data principle in scope.md.

## Output Contract (CR-01/CR-02/CR-05)

- `findings.json` is a BARE JSON ARRAY at the root. Never wrap it: `{"findings": [...]}` → validator rejects (exit 1).
- Each finding is ONE object from `schemas/findings.schema.json`.
- `Unscored` → vector `""` (EMPTY) + baseScore `0.0`. Filled vector + Unscored = validator error.
- Scored → vector `"CVSS:4.0/..."` + baseScore + severity band (Low/Medium/High/Critical).
- OSINT findings default to Unscored (asset/subdomain inventory). A dork/GitHub leak with a real exposed secret (e.g. AWS key, .env) is scored immediately — but is REPORTED, never tested.
- MANDATORY after writing: `python3 skills/reporting/scripts/validate_findings.py work/$CASE/findings/findings.json` → exit 0 or the task is NOT complete.

## Tool Selection (with Fallbacks)

| Task | Tool | Why | Fallback |
|---|---|---|---|
| Subdomains, primary | crt.sh | No API key, JSON, cert logs = subdomain goldmine | DNSDumpster web UI / `dig` + manual |
| Subdomains, depth | subfinder | Passive source network, key-less sources included | amass passive (needs key) |
| Domain basics | whois + dig | Registrant, dates, nameservers, MX/TXT (SPF/DMARC) | RDAP via curl (`rdap.org/domain/example.com`) |
| Leak hunting | Google/GitHub dorks | Highest yield; browser-based (API trips rate limits + captcha) | Manual site search, GHDB |
| IP history/exposure | shodan CLI | Open-port history, banners, CVE matching (free tier 100) | censys.io web UI / shodan web search |
| Archived URLs | wayback (web.archive.org CDX) | Deleted-but-indexed endpoints, old parameters | gau / waybackurls (same CDX backend) |
| Emails | theHarvester `-b crtsh,baidu` | Key-less sources only | hunter.io web (free tier) |
| Username presence | sherlock | Person-focused targets, ethical limits | Google `"username"` search |

Decision rule: crt.sh + subfinder for every domain. Shodan only on resolved IPs, critical IPs first (free tier). Dorks always browser/manual — never API-automated.

Tool check (MANDATORY before starting): `command -v <tool> || echo MISSING`. Missing tool → fallback above, or python3 stdlib (urllib for crt.sh/wayback CDX). Note the fallback in evidence and add missing tools to the report appendix.

## Step-by-Step Commands

### Step 1 — Case Setup and Ethics Boundary (mandatory)

```bash
CASE=$(date +%Y%m%d)-<slug>
mkdir -p work/$CASE/{evidence,scans,findings,report}
echo "target: <DOMAIN_OR_IP>" > work/$CASE/scope.md
# Note in scope.md: "public info only" — personal-data limits (KVKK/GDPR) apply.
```

Expected output: `work/$CASE/scope.md`. No auth → STOP. No request reaches the target at any step.

### Step 2 — Domain Basics

```bash
whois example.com | grep -iE "registrant|creation|expiry|name server" | head -10
dig example.com ANY +noall +answer 2>/dev/null | head -20
dig MX example.com +short && dig TXT example.com +short
```

MX/TXT reveal email infrastructure (SPF/DMARC) → feeds web-app and email-enumeration later.

### Step 3 — Subdomain Collection (passive, primary)

```bash
curl -s "https://crt.sh/?q=%25.example.com&output=json" | python3 -c "
import json,sys
seen=set()
for c in json.load(sys.stdin):
    for n in c['name_value'].split('\n'):
        n=n.strip().lstrip('*.')
        if n not in seen: seen.add(n); print(n)" | sort > work/$CASE/osint/osint-subdomains.txt
subfinder -d example.com -silent >> work/$CASE/osint/osint-subdomains.txt
sort -u work/$CASE/osint/osint-subdomains.txt -o work/$CASE/osint/osint-subdomains.txt
wc -l work/$CASE/osint/osint-subdomains.txt
```

One crt.sh request + wait — rate limit returns 429. Strip wildcards (`*.`). crt.sh is slow for big cert logs — let subfinder be the primary for large targets.

### Step 4 — Google/GitHub Dorks (browser, manual)

```
site:example.com intitle:"index of"
site:example.com ext:env OR ext:sql OR ext:bak OR ext:log
site:example.com inurl:admin OR inurl:login OR inurl:dashboard
site:example.com "password" OR "api_key" OR "BEGIN RSA PRIVATE KEY"
"example.com" filename:.env
```

API automation → IP ban + captcha. A real GitHub leak is a critical finding — REPORT it, do not test it.

### Step 5 — IP Resolution, Shodan, Wayback

```bash
for d in $(cat work/$CASE/osint/osint-subdomains.txt); do host "$d" 2>/dev/null | grep "has address" | awk '{print $NF}'; done | sort -u > work/$CASE/osint/osint-ips.txt
shodan init <API_KEY>
while read ip; do shodan host "$ip" --fields ip_str,port,org,product,cpe --separator " " 2>/dev/null; done < work/$CASE/osint/osint-ips.txt > work/$CASE/osint/osint-shodan.txt
curl -s "https://web.archive.org/cdx/search/cdx?url=example.com/*&output=json&fl=original&collapse=urlkey" | python3 -c "
import json,sys
for row in json.load(sys.stdin)[1:]: print(row[0])" | grep -iE "admin|api|backup|config|test|dev|\.env|\.sql" | head -50
```

Free shodan = 100 queries — spend on critical IPs first. Archived endpoints on the same domain stay in scope.

### Step 6 — Emails / Usernames

```bash
theHarvester -d example.com -b crtsh,baidu -l 200 -f work/$CASE/osint/osint-emails.html
sherlock "username" --timeout 5 --print-found
```

Key-less sources only (`-b crtsh,baidu` — other sources demand API keys). Found credentials are NOT tested — that is active testing with its own permission gate.

### Step 7 — Normalize to Findings

```bash
python3 skills/osint/scripts/normalize_osint.py work/$CASE/osint/osint-subdomains.txt --target example.com
python3 skills/reporting/scripts/validate_findings.py work/$CASE/findings/findings.json   # exit 0 required
```

Normalizer parses subfinder JSONL, crt.sh JSON, or a plain subdomain list → one asset finding per unique subdomain (wildcards stripped, sources merged). Dork/GitHub leaks → scored findings with evidence URL.

## Edge Cases

- **crt.sh rate limit (429)**: one request + wait; for large targets use `subfinder` as primary passive source and batch crt.sh queries.
- **Google captcha / rate limit**: automated dork queries trigger captcha + IP ban — use the browser manually, space queries, never script the search API.
- **GitHub search API 403 (limit)**: search in browser with a logged-in session; parse results manually.
- **Shodan free tier exhausted**: 100 queries gone → censys.io web UI or shodan web search; spend remaining queries on the most critical IPs first.
- **whois privacy-protected**: registrant fields empty → rely on DNS (MX/TXT/NS) and tech fingerprints instead; note the gap.
- **Wildcard certs / CDN IPs**: `*.example.com` entries pollute the list; dedupe after stripping `*.`, and don't attribute a shared CDN IP to one host.
- **sherlock false positives**: profile pages change; verify each hit manually, keep `--timeout` low to avoid bans.
- **Wayback flood**: thousands of URLs → `collapse=urlkey` dedupes; filter interesting extensions and `head -50`; same-domain endpoints stay in scope.

## Pitfalls

| Pitfall | Result | Avoidance |
|---|---|---|
| Active tools during OSINT | Passive boundary broken, detection | Passive only; active = recon |
| Dork API automation | IP ban + captcha wall | Browser, manual |
| Shodan limit ignored | 100 queries gone, mid-work stop | Critical IPs first |
| All theHarvester sources | API-key errors, empty results | `-b crtsh,baidu` only |
| Exploiting a found leak | Unauthorized active test | Report; verify with separate permission |
| No privacy boundary | KVKK/GDPR violation | "Public info" note, minimum data |
| crt.sh rate limit ignored | 429, empty list | One request + wait |
| Archived endpoints dropped | Attack surface missed | Same domain = in scope — report |

## References

- OWASP WSTG "Information Gathering" (WSTG-INFO-01..09, passive sections)
- MITRE ATT&CK Reconnaissance (TA0043): T1596 search open technical databases, T1593 search open websites/domains
- Google Hacking Database (exploit-db.com/google-hacking-database)
- Shodan search query reference
- `skills/osint/references/dorks-library.md` (30+ ready dorks)
- Research source: `research/osint.md` (§1 tool comparison, §2 step-by-step, §4 pitfalls)
