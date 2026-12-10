---
name: sigma-release-engineering
description: Build integrity, verification gates, save compatibility, device matrix, exploit smoke test, store metadata, rollback plan - evidence-gated go/no-go.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Release Engineering

Use before publishing any build, updating a live place, shipping a mobile release, or deploying to production. This skill implements the release-verifier methodology with evidence gates.

## When to use this skill

- "Is this build ready to ship?"
- Pre-release checklist for any deliverable
- Automated CI/CD gate
- Rollback planning

Do not use it for development builds or internal testing.

## Prerequisites

- SIGMA runtime
- Built artifact (binary, APK, place file, package, zip)
- Test suite that passes
- Verification evidence from previous stages

## Release Gates (All Must Pass)

### Gate 1: Build Integrity
- [ ] Reproducible build (same source → same hash)
- [ ] No debug symbols / source maps in release (unless intended)
- [ ] Correct version number in metadata
- [ ] Signing verified (if applicable)
- [ ] SBOM generated (CycloneDX/SPDX)

```bash
# Example: verify APK
apksigner verify --print-certs app-release.apk
# Example: verify Python package
twine check dist/*
```

### Gate 2: Save/State Compatibility
- [ ] Forward compatibility: old saves load in new version
- [ ] Backward compatibility: new saves don't break old version (if rolling back)
- [ ] Migration scripts tested (up + down)
- [ ] Schema version bumped correctly

```bash
# Run migration tests
python -m pytest tests/test_migrations.py -v
```

### Gate 3: Device/Environment Matrix
- [ ] Tested on minimum supported spec
- [ ] Tested on target platforms (Android versions, OS versions, browsers)
- [ ] Performance budget met (FPS, memory, load time, battery)
- [ ] No crashes on stress test (10 min minimum)

```bash
# Record device matrix results
sigma memory put --layer knowledge --key "release:device-matrix:<version>" \
  --content "<matrix results>" --tags "release,device-matrix"
```

### Gate 4: Exploit/Security Smoke Test
- [ ] No debug endpoints exposed
- [ ] Authz checks on all mutation endpoints
- [ ] Rate limits enforced
- [ ] Input validation on all entry points
- [ ] No secrets in build artifacts
- [ ] Dependency audit clean (critical/high)

```bash
# Run security checks
python3 -m sigma audit --json
pip-audit --format=json
```

### Gate 5: Store/Platform Metadata
- [ ] Description accurate (no misleading claims)
- [ ] Screenshots/videos match actual build
- [ ] Permissions justified and minimal
- [ ] Age rating correct
- [ ] Privacy policy URL valid
- [ ] Support contact works

### Gate 6: Rollback Plan
- [ ] Previous version identified and accessible
- [ ] Rollback procedure documented (step-by-step)
- [ ] Rollback tested in staging
- [ ] Data migration rollback tested
- [ ] Communication template ready

```bash
# Rollback plan template
cat > rollback-plan.md << 'EOF'
# Rollback Plan for <version>
Previous version: <version>
Artifact location: <url/path>
Steps:
1. <step 1>
2. <step 2>
Verification: <how to confirm rollback worked>
Communication: <template>
EOF
```

## Go/No-Go Decision

**GO** only if:
- All 6 gates PASS (evidence recorded)
- No critical/high security findings
- Rollback plan exists and tested
- Stakeholder sign-off (if required)

**NO-GO** if:
- Any gate FAILS
- Critical/high security finding unaddressed
- Rollback plan missing or untested
- Evidence missing for any gate

## Evidence Package

Every release produces an evidence package:

```
release-evidence-<version>.json
{
  "version": "1.2.3",
  "built_at": "2026-12-10T12:00:00Z",
  "gates": {
    "build_integrity": {"status": "pass", "evidence": ["sha256:...", "sbom:..."]},
    "save_compatibility": {"status": "pass", "evidence": ["test_report:..."]},
    "device_matrix": {"status": "pass", "evidence": ["device_results:..."]},
    "security_smoke": {"status": "pass", "evidence": ["audit:...", "dep_audit:..."]},
    "store_metadata": {"status": "pass", "evidence": ["metadata_checklist:..."]},
    "rollback_plan": {"status": "pass", "evidence": ["rollback_plan.md"]}
  },
  "verdict": "go",
  "approver": "role:release-engineer",
  "sha256": "<artifact hash>"
}
```

Save: `sigma memory put --layer knowledge --key "release:evidence:<version>" --content "<json>"`

## Rules

- **No gate skipping.** A "quick release" without gates is not a release.
- **Evidence over assertions.** "Tests pass" ≠ evidence. Show the test report.
- **Rollback is not optional.** If you can't rollback, you can't release.
- **One version, one evidence package.** Immutable once created.
- **Secrets never in evidence.** Redact before saving.

## Failure modes

| Symptom | Cause | Action |
|---------|-------|--------|
| Gate fails at last minute | Gates run too late | Run gates in CI on every PR |
| Rollback untested | "Never needed before" | Test rollback every release |
| Metadata mismatch | Manual copy-paste | Generate metadata from build |
| "It works on my machine" | No device matrix | Require matrix evidence |

## Verification

- All 6 gates have recorded evidence (files, hashes, test reports)
- Evidence package JSON exists and validates
- `sigma verify report` shows `release-engineering` capability updated
- Rollback plan file exists and is readable

## Integration with SIGMA Runtime

The orchestrator's final stage before `complete` verdict should include a release engineering task for deliverables.

```bash
# Explicit release verification
sigma plan "Verify release candidate v1.2.3 for production" --executor model
sigma run "Verify release candidate v1.2.3 for production" --executor model
```