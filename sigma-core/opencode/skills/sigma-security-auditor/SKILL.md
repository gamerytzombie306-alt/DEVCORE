---
name: sigma-security-auditor
description: Audit code, dependencies, permissions and configurations for vulnerabilities - OWASP, supply chain, secrets, auth, input validation.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Security Auditor

Use when you need to review code or a project for security issues before release, after adding a dependency, when handling user input, or when asked for a security review.

## When to use this skill

- Pre-release security audit
- New dependency added (supply chain)
- Authentication/authorization changes
- Input handling / API endpoints
- Configuration review
- After a security incident

Do not use it for routine code reviews that don't touch security boundaries.

## Prerequisites

- SIGMA runtime
- Access to codebase and dependency files
- Network for vulnerability database checks (optional)

## Workflow

### 1. Scope Definition

Define what is being audited:
- **Code paths** (specific modules, new changes, whole repo)
- **Dependencies** (direct, transitive, dev vs prod)
- **Configuration** (env, config files, secrets management)
- **Infrastructure** (if applicable)

### 2. Dependency Audit (Supply Chain)

```bash
# Python
pip-audit --format=json  # or safety check
# Node
npm audit --json
# Cargo
cargo audit --json
```

**Check for each dependency:**
- [ ] Known vulnerabilities (CVE/GHSA)
- [ ] Maintenance status (last commit, release frequency)
- [ ] Licence compatibility
- [ ] Install scripts (pre/post install hooks)
- [ ] Transitive risk (what does it pull in?)
- [ ] Pinning (exact versions in lockfile)

**Record:** `sigma memory put --layer failure --key "dep-audit:<name>" --content "<findings>"`

### 3. Static Code Analysis

**Secrets scanning:**
```bash
# Built-in sigma secrets scanner
python3 -c "from sigma.security.secrets import scan_file; print(scan_file('path'))"
# Or external
gitleaks detect --source .
trufflehog filesystem .
```

**OWASP Top 10 checks (code review):**

| Category | What to look for |
|----------|------------------|
| A01: Broken Access Control | Missing authz checks, IDOR, forced browsing |
| A02: Cryptographic Failures | Weak hashes, hardcoded keys, TLS misconfig |
| A03: Injection | SQLi, command injection, LDAP, NoSQL, template |
| A04: Insecure Design | Missing threat model, business logic flaws |
| A05: Security Misconfiguration | Default creds, open ports, verbose errors, CORS |
| A06: Vulnerable Components | Covered in dependency audit |
| A07: Auth Failures | Weak passwords, session fixation, MFA missing |
| A08: Software Integrity | Unsigned releases, CI/CD tampering, supply chain |
| A09: Logging Failures | No audit trail, PII in logs, insufficient monitoring |
| A10: SSRF | User-controlled URLs, internal metadata access |

**Input validation checklist:**
- [ ] All external input validated (type, length, format, range)
- [ ] Allow-list preferred over block-list
- [ ] Encoding/output escaping for context (HTML, SQL, shell, JSON)
- [ ] File upload: type, size, name sanitization, storage location
- [ ] Deserialization: safe libraries, no arbitrary code execution

### 4. Configuration Review

- [ ] No secrets in config files (use env vars / vault)
- [ ] Debug/profiling endpoints disabled in prod
- [ ] TLS enforced, HSTS, secure headers
- [ ] CORS: specific origins, not `*`
- [ ] Rate limiting on auth and expensive endpoints
- [ ] Principle of least privilege (files, network, processes)

### 5. Runtime/Behavioural Checks (if applicable)

- [ ] Fuzz critical parsers/handlers
- [ ] Check error messages don't leak stack traces / internals
- [ ] Verify authz on every mutation endpoint
- [ ] Test for IDOR (access other users' resources)
- [ ] Check for race conditions in state changes

### 6. Report

```
# Security Audit Report
Date: <ISO8601>
Scope: <paths, deps, config>
Auditor: <role/model>

## Summary
- Critical: <count>
- High: <count>
- Medium: <count>
- Low: <count>
- Info: <count>

## Findings
### [CRITICAL] <Title>
- **Location:** file:line or dep@version
- **Description:** What is vulnerable
- **Impact:** What an attacker can do
- **Evidence:** Code snippet, CVE, test case
- **Remediation:** Specific fix
- **References:** CVE, OWASP, advisory URL

...

## Dependency Risks
| Package | Version | Vulnerabilities | Maintenance | Licence | Action |
|---------|---------|-----------------|-------------|---------|--------|

## Configuration Issues
| Setting | Current | Recommended | Risk |
|---------|---------|-------------|------|

## Verification
- All findings have evidence (code location, CVE, test)
- Remediation steps are specific and testable
- Report saved to memory (failure layer for issues, knowledge for clean)
```

## Rules

- **No vulnerability without evidence.** CVE number, code location, or working exploit.
- **Severity must be justified.** Use CVSS or OWASP risk rating methodology.
- **False positives are findings too.** Document why something flagged is safe.
- **Never log secrets.** Redact in all outputs.
- **Supply chain = code.** A malicious dependency is as dangerous as a bug in your code.

## Failure modes

| Symptom | Cause | Action |
|---------|-------|--------|
| "No issues found" on large codebase | Incomplete scope | Expand scope, check dependencies |
| Only finds low-severity | Tool limitations | Manual review of authz, crypto, logic |
| Dependency audit fails offline | No network | Cache vulnerability DB, note limitation |
| Too many findings to triage | No prioritization | Focus on critical/high + internet-facing first |

## Verification

- Audit report exists with evidence for every finding
- Dependency scan ran and output recorded
- Configuration issues documented
- Report saved to memory with `security-audit` tag
- `sigma verify report` capability `security-audit` updated

## Integration with SIGMA Runtime

The `security` role in the orchestrator runs this audit after implementation. It blocks release if critical/high findings exist.

```bash
# Explicit security audit
sigma plan "Audit the new authentication module for OWASP Top 10" --executor model
sigma run "Audit the new authentication module for OWASP Top 10" --executor model
```