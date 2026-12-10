# SECURITY_SKILLS

Security-related skills in DEVCORE and the V2 plan.

## Existing skills (implemented)

| Skill | Scope |
| --- | --- |
| `security-auditor` | Audit code, apps and agent setups: threat model (STRIDE), OWASP, authn/authz, input handling, secrets, SSRF, prompt injection, supply chain. |
| `multiplayer-security-auditor` | Exploitability audit for server-authoritative games (Roblox): remote trust, rate limits, duplication, stat manipulation, save tampering. |
| `dependency-auditor` | Dependency inventory, licence compliance, vulnerability triage, supply-chain hardening. |
| `roblox-master-engineer` | Includes security non-negotiables: server authority, remote validation, secret-free place files. |
| `security-and-hardening` (imported) | Web security hardening patterns (OWASP Top Ten). |
| `scan_secrets.py` (tool) | Pattern scan for secrets. |

## V2 security domain (planned)

Authorized penetration testing, red-team exercises, blue-team operations,
Wi-Fi/WPA auditing, web/API security, bug bounty research, CTF lab, digital
forensics, malware analysis in isolated environments, reverse engineering,
cloud/container security, OSINT, threat intelligence, incident response, AI
application security, prompt injection evaluation.

Rules for any new security skill:

- Explicit authorization boundary (authorized target list required).
- Fail-closed behavior; no destructive commands without confirmation.
- Local, isolated test environments only.
- No credential exfiltration, no arbitrary network scanning without
  authorization.

## Non-negotiable policy (see SECURITY.md)

- Never bypass provider safeguards, access controls or licensing.
- Never claim a model is "uncensored" without measured evidence.
