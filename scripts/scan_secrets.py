#!/usr/bin/env python3
"""Scan the repository for likely secrets.

Pattern-based and deliberately conservative: placeholders such as `<token>`,
`YOUR_KEY`, `xxx` and `example` are ignored. Findings are reported with file and
line only; matched values are never printed.

Exit code 0 = clean, 1 = potential secret found.
"""
from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "dist", "build", "licenses"}
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".zip", ".glb", ".fbx", ".blend"}
ALLOWLIST_HINTS = (
    "example",
    "placeholder",
    "your_",
    "your-",
    "<",
    "xxx",
    "redacted",
    "dummy",
    "sample",
    "test_",
    "fake",
    "change_me",
    "changeme",
)

PATTERNS = [
    ("private-key", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("github-pat-fine", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{60,}\b")),
    ("slack-token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("openai-key", re.compile(r"\bsk-[A-Za-z0-9]{32,}\b")),
    ("anthropic-key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b")),
    ("stripe-key", re.compile(r"\b(sk|rk)_(live|test)_[A-Za-z0-9]{16,}\b")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    (
        "generic-assignment",
        re.compile(
            r"(?i)\b(api[_-]?key|secret|password|passwd|access[_-]?token|client[_-]?secret)\b"
            r"\s*[:=]\s*[\"']([^\"'\s]{16,})[\"']"
        ),
    ),
]


def is_placeholder(value: str) -> bool:
    low = value.lower()
    return any(h in low for h in ALLOWLIST_HINTS)


def main() -> int:
    findings = []
    scanned = 0
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            path = os.path.join(base, name)
            if os.path.splitext(name)[1].lower() in SKIP_EXT:
                continue
            try:
                if os.path.getsize(path) > 2_000_000:
                    continue
                text = open(path, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            scanned += 1
            for lineno, line in enumerate(text.splitlines(), 1):
                for kind, pattern in PATTERNS:
                    for m in pattern.finditer(line):
                        value = m.group(m.lastindex) if m.lastindex else m.group(0)
                        if is_placeholder(value):
                            continue
                        findings.append(
                            (os.path.relpath(path, ROOT), lineno, kind)
                        )

    for path, lineno, kind in findings:
        print(f"POTENTIAL SECRET  {path}:{lineno}  ({kind})")
    print(f"files scanned: {scanned}, findings: {len(findings)}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
