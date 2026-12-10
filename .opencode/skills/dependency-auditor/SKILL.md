---
name: dependency-auditor
description: Audit third-party dependencies and supply-chain risk — licences, vulnerabilities, maintenance health, install scripts, pinning and removal plans. Use when adding a package, before release, or when a transitive dependency is compromised or unmaintained.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: security
  devcore/version: 1.0.0
---

# Dependency Auditor

Every dependency is **code you ship and a maintainer you trust**. Audit before
adding, and keep an inventory you can act on.

## When to use this skill

- Adding a new library or plugin.
- Before a release or a security review.
- A dependency is deprecated, unmaintained, or changed ownership.
- Licence compliance for a distributed product.
- Supply-chain incident (a popular package compromised).

## Required inputs

1. Manifest and lockfile(s): `package.json`, `requirements.txt`, `Cargo.toml`,
   `go.mod`, `*.csproj`, Roblox `wally.toml`, plugin lists.
2. Distribution model (SaaS, app store, open source) — affects licence obligations.
3. Whether the code ships to clients (bundle size, source exposure).
4. Current scanner output (if any).

## Workflow

### 1. Inventory

Produce a table of direct dependencies:

| Package | Version | Direct/Transitive | Licence | Last release | Maintainers | Install scripts | Needed? |
| --- | --- | --- | --- | --- | --- | --- | --- |

Then transitive count and depth. A 3-line utility pulling 80 packages is a
decision, not a convenience.

### 2. Justify each addition

Answer:
- What does it do that 30 lines of our code cannot?
- Who maintains it, and since when?
- What is the bus factor? (one maintainer with no succession is a risk)
- Does it have install scripts (npm `preinstall`/`postinstall`, pip build hooks)?
- Does it phone home at runtime?
- What is the exit cost if abandoned?

If the answer is "it saves an hour", do not add it.

### 3. Health signals

| Signal | Healthy | Warning | Avoid |
| --- | --- | --- | --- |
| Last release | < 6 months | 6–18 months | > 2 years |
| Open critical issues | few, triaged | stale | ignored |
| Maintainers | ≥ 2, active | 1, active | 1, inactive |
| Downloads trend | stable/rising | flat | collapsing |
| Security policy | present | — | none |
| Tests/CI | visible | partial | none |

Stars are a popularity signal, not a maintenance signal — a repo can be popular and
dead.

### 4. Vulnerability scan

Run at least two, because coverage differs:

```bash
npm audit --omit=dev
pip-audit
trivy fs --scanners vuln,secret .
osv-scanner --lockfile=package-lock.json
```

Triage by reachability: a vulnerable function never called is lower risk than one
on the request path. Record the decision, not just the CVE id.

### 5. Licence compliance

| Licence | Distribute in product | Notes |
| --- | --- | --- |
| MIT / BSD / ISC | yes | keep copyright notice |
| Apache-2.0 | yes | NOTICE file, patent grant |
| MPL-2.0 | yes | file-level copyleft |
| LGPL | careful | dynamic linking, relink ability |
| GPL/AGPL | usually no | copyleft; AGPL extends to SaaS |
| Unknown / none | no | all rights reserved by default |
| CC-BY / CC-BY-SA | assets only | attribution; SA is viral |

Generate a licence report and keep it in `LICENSES.md`. For a SaaS product, AGPL
is the trap most teams miss.

### 6. Supply-chain hardening

- Commit the lockfile; CI installs with `npm ci`, `pip install --require-hashes`.
- Pin GitHub Actions to a commit SHA.
- Disable install scripts by default where possible (`--ignore-scripts`) and
  allowlist the ones you need.
- Use a private registry proxy with an allowlist for critical projects.
- Enable 2FA/provenance on publish for your own packages.
- Watch for typosquats: verify the exact package name and publisher.
- Review lockfile diffs in PRs — a new transitive dependency is a review item.

### 7. Removal plan

For unmaintained or risky dependencies:

1. Measure usage (`grep`, bundle analysis).
2. Write a shim with the same interface.
3. Replace behind the shim; ship.
4. Delete the dependency and the shim.

Never fork-and-forget: a fork inherits the maintenance burden.

### 8. Report

Include: inventory, licence summary, vulnerability triage with reachability,
outdated/abandoned list, install-script list, and an action plan with owners.

## Expected outputs

- Dependency inventory table.
- Justification note for each new direct dependency.
- Scanner output with triage decisions.
- Licence report and compatibility verdict for the distribution model.
- Supply-chain hardening checklist results.
- Removal/replacement plan for risky packages.

## Quality checklist

- [ ] Lockfile committed; CI uses it.
- [ ] Every direct dependency justified.
- [ ] No unknown licences in distributed code.
- [ ] Vulnerabilities triaged by reachability.
- [ ] Install scripts reviewed or disabled.
- [ ] CI actions pinned by SHA.
- [ ] Abandoned packages have a replacement plan.
- [ ] Licence report updated at release.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Trusting stars | unmaintained dependency | check releases |
| Ignoring transitive | hidden GPL | full tree scan |
| Auto-updating deps | surprise breakage | lockfile + review |
| Running install scripts | arbitrary code | allowlist/disable |
| Fork-and-forget | no security patches | replace or contribute |
| CVE without reachability | wasted effort | triage by call path |

## Verification requirements

- Re-run scanners after changes; compare against the previous report.
- Confirm the lockfile diff matches the intended version change.
- Confirm no new install scripts appeared.
- Confirm licence report includes every shipped package.

## References

- `../../../references/dependency-inventory-template.md`
- `LICENSES.md` (this repository)
- `security-auditor` · `quality-control-director`.
