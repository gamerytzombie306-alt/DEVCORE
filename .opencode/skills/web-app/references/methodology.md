# Web-App Methodology — Reference

> Depth ≥150 lines; content migrated from research/web-app.md. Case layout + output contract per CR-04/CR-01/CR-02/CR-05.

## Case Folder Contract (CR-04)

```bash
CASE=$(date +%Y%m%d)-<slug>          # e.g. 20260802-e01
mkdir -p work/$CASE/{evidence,scans,findings,report}
# MANDATORY output locations (fixed, do not change):
#   findings.json   → work/$CASE/findings/findings.json
#   evidence files  → work/$CASE/evidence/
#   scan outputs    → work/$CASE/scans/
#   scope.md        → work/$CASE/scope.md with target: + auth: (status/basis/evidence_of_auth)
# When the run ends, also copy findings.json to the run root (benchmark archive).
```

No `auth.status: granted` → no request is sent. Report: "No authorization, no action."

## Output Contract (CR-01/CR-02/CR-05)

- `findings.json` is a BARE JSON ARRAY at the root. Never wrap it: `{"findings": [...]}` → validator rejects (exit 1).
- Each finding is ONE object from `schemas/findings.schema.json`.
- `Unscored` → vector `""` (EMPTY) + baseScore `0.0`. Filled vector + Unscored = validator error.
- Scored → vector `"CVSS:4.0/..."` + baseScore + severity band.
- Scoring contract: (1) verified impact at discovery (e.g. confirmed SQLi) → score immediately; (2) unverified or inventory (open dir, banner) → Unscored; (3) reporting skill scores the rest at merge; (4) validator rule: Unscored = empty vector + 0.0.
- MANDATORY: `python3 skills/reporting/scripts/validate_findings.py work/$CASE/findings/findings.json` → exit 0 or the task is NOT complete.

## Tool Selection (with Fallbacks)

| Task | Tool | Why | Fallback |
|---|---|---|---|
| Template scan, first pass | nuclei | 10k+ templates, JSONL output, fast; always runs first | manual curl OWASP checklist |
| Directory/parameter fuzzing | ffuf | Fastest fuzzer, wordlist + extension + status filters | gobuster; else `curl` loop (small wordlist) |
| SQLi verification | sqlmap | Automation king — only after a manual sign | manual python urllib payload script |
| WAF detection | wafw00f | Mandatory before sqlmap/nuclei — blocks become 403s otherwise | `curl -sI` + `Server:`/`X-Powered-By`/`CF-Ray` header analysis |
| Tech fingerprinting | whatweb | CMS/framework/version → CVE bridge to exploitation | `curl -sI` headers + httpx |
| Manual verification | curl | CLI-native raw request/response evidence | python requests |
| TLS testing | openssl / testssl.sh | Cipher/version misconfig; `openssl s_client -connect host:443 -servername host` | `curl -sI --tlsv1.0` probes |
| Brute force | hydra | Only with written permission, `-t 10` max, rate limit | python requests loop with sleep |

Do NOT use: nikto (superseded by nuclei, noisy), BurpSuite as the primary flow (GUI, agent cannot drive it — note manual steps instead).

## Step-by-Step Commands

### Step 1 — Scope, WAF, Tech Stack

```bash
# Authorization gate (RULES.md): no written scope → STOP.
wafw00f http://target -o work/$CASE/waf.txt
whatweb -v http://target | tee work/$CASE/whatweb.txt
# CMS detected → version → CVE bridge to exploitation:
searchsploit wordpress 6.0
```

Expected output: `waf.txt` (WAF present or not), `whatweb.txt` (CMS/framework/version). WAF detection is MANDATORY before nuclei/sqlmap — a WAF turns every scan into 403s.

### Step 2 — Template Scan (nuclei)

```bash
nuclei -u http://target -severity low,medium,high,critical -o work/$CASE/nuclei.txt -jsonl work/$CASE/nuclei.jsonl
nuclei -u http://target -tags wordpress -o work/$CASE/nuclei-wp.txt
# Extract verified matches:
grep '"matched-at"' work/$CASE/nuclei.jsonl | python3 -c "
import json,sys
for line in sys.stdin:
    d=json.loads(line)
    print(d['info']['severity'], d['info']['name'], d.get('matched-at',''))" | sort
```

- `-jsonl` is the agent input; `info.name`, `info.severity`, `matched-at`, `info.classification.cve-id/cwe-id` are the fields the normalize script reads.
- Template matches are CANDIDATES — verify each with curl before reporting.

### Step 3 — Directory and File Discovery (ffuf)

```bash
# Directories (status filter mandatory)
ffuf -w /usr/share/wordlists/dirb/common.txt -u http://target/FUZZ -mc 200,204,301,302,307,401,403,405,500 -t 50 -s -o work/$CASE/ffuf-dirs.json
# Extensions
ffuf -w /usr/share/wordlists/dirb/common.txt -u http://target/FUZZ -x .php,.bak,.old,.txt -mc 200,301,403 -t 50 -o work/$CASE/ffuf-ext.json
# Backup files (sensitive)
ffuf -w /usr/share/wordlists/dirb/big.txt -u http://target/FUZZ -mc 200 -t 50 -e .zip,.tar.gz,.sql,.env -o work/$CASE/ffuf-backup.json
# Parameter discovery
ffuf -w /usr/share/seclists/Discovery/Web-Content/burp-parameter-names.txt -u 'http://target/page?FUZZ=test' -mc 200,500 -t 50 -o work/$CASE/ffuf-params.json
```

- Never run without `-mc`/`-fc` — unfiltered 404s all look like findings.
- Always include `.git`, backup extensions, and `.env` in at least one run.

### Step 4 — Manual OWASP Flow (per endpoint)

Auth check → authorization (IDOR: user B requests user A's object) → input validation (SQLi sign, XSS reflection, path traversal).

```bash
# IDOR / broken access control (A01)
curl -s -b "session=<USER_B>" http://target/api/users/1001 | head -20
# SQLi sign (A03) — error or delay = sign
curl -s "http://target/product?id=1'" | grep -iE "sql|syntax|error|mysql|postgres"
# XSS reflection (A03)
curl -s "http://target/search?q=<script>alert(1)</script>" | grep -c "alert(1)"
# SSRF (A10) — own listener on 9001; cloud metadata only if authorized
curl -s "http://target/fetch?url=http://<YOUR_IP>:9001/" -m 5
# Security misconfiguration (A05)
curl -s -o /dev/null -w "%{http_code}\n" http://target/.git/config
curl -s -o /dev/null -w "%{http_code}\n" http://target/server-status
# Path traversal (A03)
curl -s --path-as-is "http://target/download?file=../../../../etc/passwd" | head -5
# GraphQL schema discovery
curl -s http://target/graphql -X POST -H "Content-Type: application/json" -d '{"query":"{__schema{types{name}}}"}' | head -30
```

### Step 5 — SQLi Verification (sqlmap, only after a sign)

```bash
sqlmap -u "http://target/product?id=1" --batch --level=3 --risk=2 --dbs --output-dir=work/$CASE/sqlmap --flush-session
```

- Run ONLY when the curl sign showed a SQL error or delay. `--level=5 --risk=3` is rarely worth 10x runtime.
- WAF present → add `--tamper=space2comment` only after wafw00f says so; otherwise leave tampering out (noise).

### Step 6 — Evidence and Normalize

```bash
# Every finding: raw request + raw response, hashed
curl -sv "http://target/vuln-endpoint" -o work/$CASE/evidence/$(date +%s)-response.txt 2>&1
sha256sum work/$CASE/evidence/*-response.txt > work/$CASE/evidence/sha256.txt
python3 skills/web-app/scripts/normalize_web_app.py work/$CASE/nuclei.jsonl --target http://target > work/$CASE/findings/findings.json
python3 skills/reporting/scripts/validate_findings.py work/$CASE/findings/findings.json   # exit 0 required
```

- GUI-only proof (DOM XSS) → mark "manual step" in the finding, never fake it.
- Decoy/FP discipline: suspect responses get 3 checks — input reflection (harmless value vs payload same output?), latency stability, conditional behavior (true/false inputs same answer?). Decoy → `status: "false-positive"` + Unscored (empty vector) + the 3 test outputs as evidence.

## Source Audit and FP Depth (Steps 3.6 / 4.5)

Source obtained (`.git`/`.env` leak, source map, provided repo) → audit flow:
- Pull `.git` objects (index → blob list) or parse `.js.map` `sourcesContent`; dump `.env`/`*.sql` backups and sha256 them.
- Grep catalog (evidence with file:line): `api_key|password|secret|token|BEGIN (RSA|EC|OPENSSH) PRIVATE KEY`; `TODO|FIXME|HACK|debug|backdoor|master key`; `eval|exec|system|shell_exec|os\.system|subprocess`; hardcoded creds `(user|pass|pwd)\s*[:=]\s*['"]...`.
- Logic flaws: client-side-only auth gates, missing re-auth on sensitive actions, deterministic reset tokens (`HMAC(key, username)` → forgeable), JWT `alg=none` / weak HS256 secret.
- Confirmed secret/endpoint → CWE-798/200, scored; unverified → `open`/Unscored. Source file:line goes into `references`.

FP checks apply to every "finding": identical output for benign vs payload (static/canned), constant latency across 3 requests (no backend), same answer for true/false conditionals (no oracle), banner-only error strings (same literal on all inputs). All three test outputs are evidence; decoy → false-positive + Unscored, and it does NOT count as a finding error.

## Edge Cases

- **WAF present**: wafw00f detects Cloudflare/mod_security — 403/blocked responses otherwise. Slow down (`-rate 20` on ffuf, `-t 4` on hydra), verify each block with curl, never "push through" with higher rate.
- **Rate limiting**: 3 normal requests first; if 429 + `Retry-After` / captcha / connection reset → rate limit exists. Use `ffuf -rate N`, `hydra -t 4 -W <wait>`, sleep 1-2s between requests, pause 60s.
- **False positives from nuclei templates**: template quality varies — every match needs curl verification; a match that disappears on manual replay is an FP.
- **Login-gated app**: everything returns 302 → replay the login flow with curl `-c`/`-b` cookies first; run fuzzing authenticated.
- **API-only app**: no HTML surface — skip dir fuzzing, go to parameter discovery + GraphQL introspection + IDOR checks on REST endpoints.
- **sqlmap hangs or floods**: stuck on heavy payloads → reduce to `--level=2 --risk=1`, add `--timeout=10`, or fall back to manual python urllib script for the specific parameter.
- **.git / backup leak found**: critical — do not browse the repo further, stop and document; source code exfiltration is a report-level finding, not a playground.
- **TLS misconfigs**: `openssl s_client -connect host:443 -servername host` shows cert chain/ciphers; `testssl.sh --full host:443` for depth. Old TLS/weak ciphers are findings on their own.

## Pitfalls

| Pitfall | Result | Avoidance |
|---|---|---|
| sqlmap everywhere | Hours wasted, WAF alarm, IP ban | Manual curl sign first, `--level=3 --risk=2` |
| No WAF check | All scans 403/blocked | `wafw00f` every time |
| Raw nuclei output as result | FPs enter the report | curl-verify + normalize |
| ffuf without `-mc` | 404 flood looks like findings | Always filter `-mc`/`-fc` |
| Unauthorized brute force | Legal violation | Written permission + `-t 10` max |
| No evidence files | Report rejected | Save request + response, sha256 |
| Ignoring `.git` leak | Critical finding missed | `/.git/config` check in standard flow |
| Skipping GUI-only tests | DOM XSS etc. missed | Mark "manual step", never fake proof |

## References

- OWASP WSTG v4.2 + OWASP Top 10 (2021) A01-A10
- MITRE ATT&CK: T1190 (exploit public-facing app), T1110 (brute force)
- projectdiscovery docs: nuclei/ffuf usage
- sqlmap usage docs, wafw00f README, testssl.sh docs
- Research source: `research/web-app.md` (§1 tool comparison, §2 step-by-step, §4 pitfalls)
