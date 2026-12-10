#!/usr/bin/env bash
# Full local check for SIGMA CORE. No third-party tools required.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== compile"
python3 -m compileall -q sigma tests scripts

echo "== unit tests"
python3 -m unittest discover -s tests -v

echo "== skill self-audit"
python3 - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, ".")
from sigma.skills import audit_skill, discover, render_audit
root = Path("opencode/skills")
bad = 0
for path in discover(root):
    audit = audit_skill(path)
    print(render_audit(audit))
    if audit.status == "quarantine":
        bad += 1
print(f"checked skills under {root}; quarantined: {bad}")
raise SystemExit(1 if bad else 0)
PY

echo "== CLI smoke (mock executor, temporary home)"
TMP_HOME="$(mktemp -d)"
trap 'rm -rf "$TMP_HOME"' EXIT
SIGMA_HOME="$TMP_HOME" python3 -m sigma audit --json >/dev/null
SIGMA_HOME="$TMP_HOME" python3 -m sigma models seed --file config/models.example.json
SIGMA_HOME="$TMP_HOME" python3 -m sigma run "smoke test of the task engine" --executor mock --json >/dev/null

echo
echo "All SIGMA checks passed."
