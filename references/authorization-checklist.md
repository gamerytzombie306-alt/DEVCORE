# Authorization Checklist

Complete before the first active command. Any "no" or "unknown" = stop.

## Engagement
- [ ] Target named exactly (domain/IP/app/SSID/account).
- [ ] Owner named (legal entity, not just a brand).
- [ ] Written permission exists (SOW, bounty scope page, CTF rules, ownership).
- [ ] Permission covers the techniques you plan (scan, exploit, social engineering, physical).
- [ ] Window with timezone and blackout periods.
- [ ] Rate limits and prohibited techniques recorded.
- [ ] Emergency contact reachable during testing.
- [ ] Stop conditions agreed (PII found, outage, critical exploit).

## Targets
- [ ] Each target resolves to an in-scope asset (not a shared CDN or third party).
- [ ] Out-of-scope assets listed and avoided.
- [ ] Test accounts provisioned; no real customer accounts.
- [ ] Credentials stored outside the prompt (env/secret manager).

## Evidence
- [ ] Command log with timestamps.
- [ ] Findings folder with hashes.
- [ ] Redaction plan for secrets and PII.
- [ ] Retention period and deletion procedure.

## Rules of engagement
- [ ] No DoS, no destructive payloads unless explicitly approved.
- [ ] No data exfiltration; stop and report if access is gained.
- [ ] Critical findings reported immediately, exploitation paused.
- [ ] Cleanup plan (test data, accounts, shells).

## Sign-off
```
Engagement:
Authorized by:
Reviewed by:
Date:
```
