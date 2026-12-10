#!/usr/bin/env python3
"""Check local Markdown links and skill reference paths.

Scans every .md file in the repository for relative links, resolves them against
the file's directory, and reports targets that do not exist. Remote URLs are not
fetched (offline-safe); pass --remote to HEAD-check http(s) links, which is slow
and flaky on mobile networks.

Exit code 0 = all local links resolve, 1 = broken links found.
"""
from __future__ import annotations

import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "dist", "build"}
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
CODE_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")


def iter_markdown():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".git")]
        for f in files:
            if f.endswith(".md"):
                yield os.path.join(base, f)


def strip_code(text: str) -> str:
    return INLINE_CODE_RE.sub("", CODE_RE.sub("", text))


def check_remote(url: str) -> str | None:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "devcore-linkcheck"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            if r.status >= 400:
                return f"HTTP {r.status}"
    except Exception as exc:  # noqa: BLE001 - report any failure
        return str(exc)
    return None


def imported_skill_root(path: str) -> str | None:
    """Return the skill directory if `path` lives in an imported (pristine) skill."""
    d = os.path.dirname(path)
    while d.startswith(ROOT) and d != ROOT:
        if os.path.exists(os.path.join(d, "UPSTREAM.md")):
            return d
        d = os.path.dirname(d)
    return None


def main() -> int:
    remote = "--remote" in sys.argv[1:]
    broken, checked, remote_checked, upstream_external = [], 0, 0, 0
    for path in iter_markdown():
        rel_file = os.path.relpath(path, ROOT)
        text = strip_code(open(path, encoding="utf-8", errors="ignore").read())
        skill_root = imported_skill_root(path)
        for target in LINK_RE.findall(text):
            target = target.strip()
            if target.startswith(("#", "mailto:")):
                continue
            if target.startswith(("http://", "https://")):
                if remote:
                    remote_checked += 1
                    err = check_remote(target.split("#")[0])
                    if err:
                        broken.append(f"{rel_file}: {target} ({err})")
                continue
            file_part = target.split("#")[0]
            if not file_part:
                continue
            resolved = os.path.normpath(os.path.join(os.path.dirname(path), file_part))
            # Imported skills are byte-identical to upstream and may reference
            # sibling skills that DEVCORE does not ship. Those are recorded in the
            # skill's UPSTREAM.md rather than patched in place.
            if skill_root and not resolved.startswith(skill_root + os.sep):
                upstream_external += 1
                continue
            checked += 1
            if not os.path.exists(resolved):
                broken.append(f"{rel_file}: {target}")

    for b in broken:
        print(f"BROKEN  {b}")
    print(
        f"local links checked: {checked}, remote checked: {remote_checked}, "
        f"broken: {len(broken)}, skipped upstream-external: {upstream_external}"
    )
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
