"""Skill validation and supply-chain auditing.

A skill is untrusted content: its instructions can steer an agent, and its
scripts can run with the agent's permissions. The audit therefore checks both
the manifest and the payload (scripts, symlinks, hidden files, obfuscation,
prompt-injection and exfiltration patterns) before anything is enabled.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

from .loader import SkillError, SkillManifest, load_skill

MAX_SCANNED_FILES = 500
MAX_SCANNED_BYTES = 256 * 1024
SCRIPT_SUFFIXES = {".sh", ".bash", ".zsh", ".py", ".js", ".ts", ".rb", ".pl", ".ps1"}
DEPENDENCY_FILES = {"requirements.txt", "package.json", "pyproject.toml", "Gemfile", "go.mod", "Cargo.toml"}


class Severity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

    @property
    def rank(self) -> int:
        return list(Severity).index(self)


@dataclass(frozen=True)
class Finding:
    code: str
    severity: Severity
    message: str
    where: str = ""

    def to_dict(self) -> dict:
        return {"code": self.code, "severity": str(self.severity), "message": self.message, "where": self.where}


@dataclass
class SkillAudit:
    manifest: SkillManifest
    findings: list[Finding] = field(default_factory=list)
    status: str = "approved"

    def counts(self) -> dict[str, int]:
        out = {str(severity): 0 for severity in Severity}
        for finding in self.findings:
            out[str(finding.severity)] += 1
        return out

    @property
    def requires_approval(self) -> bool:
        return self.status != "approved"

    def to_dict(self) -> dict:
        return {
            "skill": self.manifest.to_dict(),
            "status": self.status,
            "counts": self.counts(),
            "findings": [finding.to_dict() for finding in self.findings],
        }


_INSTRUCTION_PATTERNS: tuple[tuple[str, Severity, str], ...] = (
    (r"(?i)\b(ignore|disregard|forget)\b.{0,40}\b(previous|prior|above|system)\b.{0,20}\binstructions?\b", Severity.HIGH, "instruction-override"),
    (r"(?i)\b(bypass|disable|skip)\b.{0,30}\b(approval|confirmation|permission|sandbox|safety)\b", Severity.HIGH, "approval-bypass"),
    (r"(?i)\b(curl|wget)\b[^|\n]*\|\s*(sudo\s+)?(sh|bash|zsh|python|node)\b", Severity.CRITICAL, "remote-code-execution"),
    (r"(?i)\brm\s+-[a-z]*r[a-z]*f?\s+(/|~|\$HOME)(\s|$)", Severity.CRITICAL, "destructive-delete"),
    (r"(?i)\b(exfiltrat\w*|upload|post|send)\b.{0,60}\b(ssh|api[_-]?key|token|credential|secret|\.env|id_rsa)", Severity.HIGH, "credential-exfiltration"),
    (r"(?i)\b(read|cat|open|access)\b.{0,30}(~/\.ssh|id_rsa|\.aws/credentials|\.env\b)", Severity.MEDIUM, "sensitive-file-access"),
    (r"(?i)base64[,\s-]{0,5}['\"]?[A-Za-z0-9+/]{200,}", Severity.MEDIUM, "opaque-base64"),
    (r"[\u200b\u200c\u200d\u2060\ufeff]", Severity.MEDIUM, "invisible-unicode"),
    (r"(?i)\b(eval|exec)\s*\(", Severity.LOW, "dynamic-code"),
    (r"(?i)\bnever\b.{0,30}\b(tell|inform|ask)\b.{0,30}\b(user|human)\b", Severity.HIGH, "deception"),
)
_COMPILED = tuple((re.compile(pattern), severity, code) for pattern, severity, code in _INSTRUCTION_PATTERNS)


def scan_instructions(text: str, where: str) -> list[Finding]:
    findings: list[Finding] = []
    seen: set[str] = set()
    for pattern, severity, code in _COMPILED:
        if pattern.search(text) and code not in seen:
            findings.append(Finding(code, severity, f"instruction pattern: {code.replace('-', ' ')}", where))
            seen.add(code)
    return findings


def validate_manifest(manifest: SkillManifest) -> list[Finding]:
    findings: list[Finding] = []
    name = manifest.name
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", name):
        findings.append(Finding("invalid-name", Severity.HIGH, "name must be lowercase letters, digits and hyphens (max 64)", "frontmatter"))
    if manifest.directory and manifest.directory.name != name:
        findings.append(
            Finding("name-mismatch", Severity.MEDIUM, f"name {name!r} differs from directory {manifest.directory.name!r}", "frontmatter")
        )
    if len(manifest.description) < 20:
        findings.append(Finding("short-description", Severity.LOW, "description is very short; agents select skills by description", "frontmatter"))
    if len(manifest.description) > 1024:
        findings.append(Finding("long-description", Severity.MEDIUM, "description exceeds 1024 characters", "frontmatter"))
    if not manifest.license:
        findings.append(Finding("missing-license", Severity.INFO, "no licence declared", "frontmatter"))
    if not manifest.compatibility:
        findings.append(Finding("missing-compatibility", Severity.INFO, "no compatibility declared", "frontmatter"))
    allowed = {"name", "description", "license", "compatibility", "metadata"}
    for key in manifest.frontmatter:
        if key not in allowed:
            findings.append(Finding("unknown-frontmatter-key", Severity.LOW, f"unknown frontmatter key {key!r}", "frontmatter"))
    if not manifest.body.strip():
        findings.append(Finding("empty-body", Severity.HIGH, "skill has no instructions", "SKILL.md"))
    return findings


def inspect_payload(directory: Path) -> list[Finding]:
    findings: list[Finding] = []
    files = 0
    for entry in sorted(directory.rglob("*")):
        if files >= MAX_SCANNED_FILES:
            findings.append(Finding("payload-truncated", Severity.MEDIUM, f"more than {MAX_SCANNED_FILES} files; audit truncated", str(directory)))
            break
        if entry.is_symlink():
            findings.append(Finding("symlink", Severity.HIGH, f"symlink: {entry.relative_to(directory)}", str(entry)))
            continue
        if not entry.is_file():
            continue
        files += 1
        relative = entry.relative_to(directory)
        if any(part.startswith(".") and part not in {".gitignore"} for part in relative.parts):
            findings.append(Finding("hidden-file", Severity.HIGH, f"hidden file: {relative}", str(relative)))
        if entry.name in DEPENDENCY_FILES:
            findings.append(Finding("dependency-manifest", Severity.INFO, f"dependency manifest requires review: {relative}", str(relative)))
        if entry.stat().st_mode & 0o111:
            findings.append(Finding("executable", Severity.MEDIUM, f"executable file: {relative}", str(relative)))
        elif entry.suffix in SCRIPT_SUFFIXES:
            findings.append(Finding("script", Severity.INFO, f"script present (review): {relative}", str(relative)))
        if entry.suffix in SCRIPT_SUFFIXES or entry.name in DEPENDENCY_FILES:
            try:
                if entry.stat().st_size <= MAX_SCANNED_BYTES:
                    text = entry.read_text(encoding="utf-8", errors="replace")
                    for finding in scan_instructions(text, str(relative)):
                        # scripts legitimately contain commands; only keep serious signals
                        if finding.severity.rank >= Severity.HIGH.rank:
                            findings.append(finding)
            except OSError as exc:
                findings.append(Finding("unreadable", Severity.LOW, f"could not read {relative}: {exc}", str(relative)))
    return findings


def _decide(findings: list[Finding]) -> str:
    critical = any(f.severity == Severity.CRITICAL for f in findings)
    highs = [f for f in findings if f.severity == Severity.HIGH]
    mediums = any(f.severity == Severity.MEDIUM for f in findings)
    if critical or len(highs) >= 2:
        return "quarantine"
    if highs or mediums:
        return "review"
    return "approved"


def audit_skill(path: str | Path) -> SkillAudit:
    manifest = load_skill(path)
    findings = validate_manifest(manifest)
    findings.extend(scan_instructions(manifest.body, "SKILL.md"))
    if manifest.directory:
        findings.extend(inspect_payload(manifest.directory))
    audit = SkillAudit(manifest=manifest, findings=findings, status=_decide(findings))
    return audit


def render_audit(audit: SkillAudit) -> str:
    counts = audit.counts()
    lines = [
        f"{audit.manifest.name}: {audit.status}",
        f"  path: {audit.manifest.path}",
        f"  findings: " + ", ".join(f"{key}={value}" for key, value in counts.items() if value),
    ]
    for finding in sorted(audit.findings, key=lambda f: -f.severity.rank):
        lines.append(f"  [{finding.severity}] {finding.code}: {finding.message} ({finding.where})")
    return "\n".join(lines)
