#!/usr/bin/env bash
# Build a release archive of the SIGMA CORE project with SHA-256 checksums.
set -euo pipefail
cd "$(dirname "$0")/.."

VERSION="$(python3 -c 'import sigma; print(sigma.__version__)')"
OUT="dist/sigma-core-${VERSION}"
rm -rf "$OUT"
mkdir -p "$OUT"

# Copy the project, excluding runtime state, caches and prior artifacts.
python3 - "$OUT" <<'PY'
import shutil, sys
from pathlib import Path
target = Path(sys.argv[1])
root = Path(".")
exclude_dirs = {".sigma", "__pycache__", "dist", ".git", "artifacts"}
exclude_suffixes = {".pyc", ".sqlite3", ".sqlite3-wal", ".sqlite3-shm", ".zip"}
for item in sorted(root.iterdir()):
    if item.name in exclude_dirs or item.suffix in exclude_suffixes:
        continue
    destination = target / item.name
    if item.is_dir():
        shutil.copytree(item, destination, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".sigma", "*.sqlite3*"))
    else:
        shutil.copy2(item, destination)
PY

# Convenience: the example config at the project root.
if [ ! -f "$OUT/sigma.toml" ]; then
    cp config/sigma.example.toml "$OUT/sigma.toml"
fi

ZIP="dist/sigma-core-${VERSION}.zip"
rm -f "$ZIP"
(cd dist && zip -qr "sigma-core-${VERSION}.zip" "sigma-core-${VERSION}")
(cd dist && sha256sum "sigma-core-${VERSION}.zip" > "sigma-core-${VERSION}.zip.sha256")
echo "built $ZIP"
cat "dist/sigma-core-${VERSION}.zip.sha256"
