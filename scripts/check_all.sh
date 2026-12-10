#!/usr/bin/env bash
# Run every DEVCORE check. Used by CI and by humans before a release.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== validate skills"
python3 scripts/validate_skills.py

echo "== check links"
python3 scripts/check_links.py

echo "== scan secrets"
python3 scripts/scan_secrets.py

echo "== indexes up to date"
python3 scripts/build_index.py --check
python3 scripts/build_catalog.py --check

echo "== self-tests"
python3 tests/test_devcore.py

echo
echo "All checks passed."
