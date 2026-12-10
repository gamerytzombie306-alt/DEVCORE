"""Secret detection and redaction.

Used before anything is logged, stored in memory, written to evidence, or sent
to a model. Patterns are deliberately conservative: false positives cost a
glance, leaked credentials cost everything.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Mapping

# Values that look like credentials but are placeholders are ignored.
_PLACEHOLDER_MARKERS = (
    "example",
    "placeholder",
    "your_",
    "your-",
    "changeme",
    "redacted",
    "dummy",
    "xxxx",
    "todo",
    "none",
    "null",
    "env:",
    "test-",
    "<",
    ">",
    "${",
    "$(",
)


@dataclass(frozen=True)
class Finding:
    kind: str
    start: int
    end: int
    preview: str

    @property
    def length(self) -> int:
        return self.end - self.start


def _mask(value: str) -> str:
    value = value.strip()
    if len(value) <= 6:
        return "\u2026"
    return f"{value[:3]}\u2026{value[-2:]}"


def _is_placeholder(value: str) -> bool:
    lowered = value.strip().strip("'\"").lower()
    if not lowered:
        return True
    return any(marker in lowered for marker in _PLACEHOLDER_MARKERS)


# Ordered specific -> generic. Each pattern's secret span is group 1 when the
# pattern defines a group, else the whole match.
_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private_key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("telegram_bot_token", re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b")),
    ("api_key", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}\b")),
    ("bearer_token", re.compile(r"(?i)\bBearer\s+([A-Za-z0-9._~+/-]{16,}=*)")),
    (
        "assigned_secret",
        re.compile(
            r"(?i)\b(?:api[_-]?key|secret|token|passw(?:or)?d|credential)\b"
            r"\s*[:=]\s*['\"]?([^\s'\"]{8,})"
        ),
    ),
)


def scan(text: str) -> list[Finding]:
    """Return non-overlapping credential findings in ``text``."""
    if not text:
        return []
    raw: list[Finding] = []
    for kind, pattern in _PATTERNS:
        for match in pattern.finditer(text):
            value = match.group(1) if match.groups() else match.group(0)
            if _is_placeholder(value):
                continue
            start, end = match.span(1) if match.groups() else match.span(0)
            raw.append(Finding(kind=kind, start=start, end=end, preview=_mask(value)))
    raw.sort(key=lambda f: (f.start, -(f.end - f.start)))
    findings: list[Finding] = []
    last_end = -1
    for finding in raw:
        if finding.start >= last_end:
            findings.append(finding)
            last_end = finding.end
    return findings


def contains_secret(text: str) -> bool:
    return bool(scan(text))


def redact(text: str, replacement: str = "REDACTED") -> str:
    """Replace every detected credential span with ``[REDACTED:<kind>]``."""
    findings = scan(text)
    if not findings:
        return text
    parts: list[str] = []
    cursor = 0
    for finding in findings:
        parts.append(text[cursor : finding.start])
        parts.append(f"[{replacement}:{finding.kind}]")
        cursor = finding.end
    parts.append(text[cursor:])
    return "".join(parts)


def redact_mapping(data: Mapping[str, str]) -> dict[str, str]:
    """Redact all values of a mapping (e.g. an environment dump).

    Every value is scanned, not only values under sensitive names: a token can
    hide under an innocent variable name.
    """
    return {key: redact(value) for key, value in data.items()}


_SENSITIVE_NAME = re.compile(
    r"(?i)(api[_-]?key|secret|token|passw|credential|private[_-]?key|auth|cookie)"
)


def is_sensitive_name(name: str) -> bool:
    return bool(_SENSITIVE_NAME.search(name))


def assert_clean(text: str, context: str = "value") -> None:
    """Raise ``ValueError`` if ``text`` contains something that looks like a secret."""
    findings = scan(text)
    if findings:
        kinds = ", ".join(sorted({f.kind for f in findings}))
        raise ValueError(f"refusing to store secret-like {context} ({kinds})")
