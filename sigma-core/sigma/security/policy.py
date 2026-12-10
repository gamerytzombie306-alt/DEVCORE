"""Command risk classification, path sandboxing, approvals and audit logging.

The policy is fail-closed: an unknown command is not treated as safe, and a
consequential action without an approver is denied rather than allowed.
"""

from __future__ import annotations

import json
import os
import re
import shlex
from dataclasses import dataclass, field
from enum import IntEnum
from pathlib import Path
from typing import Callable, Iterable, Mapping

from ..util import utc_now
from .secrets import redact


class Risk(IntEnum):
    SAFE = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

    @property
    def label(self) -> str:
        return self.name.lower()


@dataclass(frozen=True)
class CommandAssessment:
    command: str
    executable: str
    risk: Risk
    reasons: tuple[str, ...] = ()

    @property
    def requires_approval(self) -> bool:
        return self.risk >= Risk.HIGH

    @property
    def blocked_by_default(self) -> bool:
        return self.risk >= Risk.CRITICAL

    def to_dict(self) -> dict:
        return {
            "command": self.command,
            "executable": self.executable,
            "risk": self.risk.label,
            "reasons": list(self.reasons),
            "requires_approval": self.requires_approval,
        }


_READ_ONLY = {
    "ls", "cat", "head", "tail", "grep", "rg", "find", "wc", "sort", "uniq",
    "diff", "stat", "file", "which", "whoami", "pwd", "echo", "printf", "date",
    "du", "df", "tree", "jq", "sed", "awk", "cut", "tr", "basename", "dirname",
    "realpath", "readlink", "sha256sum", "md5sum", "uname", "id", "env",
}

_DESTRUCTIVE_CRITICAL = {
    "mkfs", "wipefs", "shred", "fdisk", "parted", "mkswap", "poweroff", "reboot",
    "shutdown", "halt", "init",
}

_DEVICE_CONTROL = {"sudo", "su", "adb", "fastboot", "rish", "shizuku"}


def _tokens(command: str) -> list[str] | None:
    try:
        return shlex.split(command, posix=True)
    except ValueError:
        return None


def _has_flag(args: Iterable[str], *flags: str) -> bool:
    """True when any flag is present, including combined short flags (-rf)."""
    for arg in args:
        if arg == "--":
            break
        if arg in flags:
            return True
        if arg.startswith("-") and not arg.startswith("--") and len(arg) > 2:
            short = arg[1:]
            for flag in flags:
                if len(flag) == 2 and flag[0] == "-" and flag[1] in short:
                    return True
    return False


def classify_command(command: str) -> CommandAssessment:
    """Classify a shell command by destructive / consequential potential."""
    text = (command or "").strip()
    if not text:
        return CommandAssessment(command=command, executable="", risk=Risk.SAFE, reasons=("empty",))

    reasons: list[str] = []
    risk = Risk.SAFE

    def raise_to(level: Risk, reason: str) -> None:
        nonlocal risk
        reasons.append(reason)
        if level > risk:
            risk = level

    tokens = _tokens(text)
    if tokens is None:
        return CommandAssessment(
            command=command,
            executable="",
            risk=Risk.MEDIUM,
            reasons=("unparseable shell quoting",),
        )
    executable = os.path.basename(tokens[0]) if tokens else ""
    args = tokens[1:]

    # Raw-text checks (shell composition is invisible to shlex).
    lowered = text.lower()
    if re.search(r":\s*\(\s*\)\s*\{.*\|.*&", text):
        raise_to(Risk.CRITICAL, "fork bomb pattern")
    if re.search(r"\b(curl|wget)\b[^|]*\|\s*(sudo\s+)?(sh|bash|zsh|python[0-9.]*|node)\b", text):
        raise_to(Risk.HIGH, "pipes downloaded content into an interpreter")
    if re.search(r"\b(cat|echo)\b[^|]*\|\s*(sh|bash)\b", text):
        raise_to(Risk.HIGH, "pipes content into a shell")
    if re.search(r"\b(drop\s+table|truncate\s+table|delete\s+from)\b", lowered) and not re.search(
        r"\bdelete\s+from\b.+\bwhere\b", lowered
    ):
        raise_to(Risk.HIGH, "destructive SQL without a WHERE clause")
    if re.search(r">\s*/dev/(sd|block|mmcblk)", text):
        raise_to(Risk.CRITICAL, "writes to a block device")

    if executable in _DESTRUCTIVE_CRITICAL:
        raise_to(Risk.CRITICAL, f"system-level destructive command: {executable}")
    if executable == "dd":
        if any(a.startswith("of=/dev/") for a in args):
            raise_to(Risk.CRITICAL, "dd writing to a device")
        else:
            raise_to(Risk.HIGH, "dd can overwrite data")
    if executable in _DEVICE_CONTROL:
        raise_to(Risk.HIGH, f"external device / privilege control: {executable}")

    if executable == "rm":
        recursive = _has_flag(args, "-r", "-R", "--recursive")
        force = _has_flag(args, "-f", "--force")
        targets = [a for a in args if not a.startswith("-")]
        dangerous_targets = {"/", "/*", "~", "$HOME", "/data", "/system", "/sdcard", "."}
        if recursive and force and any(t in dangerous_targets or t.startswith("/") for t in targets):
            raise_to(Risk.CRITICAL, "recursive forced deletion of a critical path")
        elif recursive:
            raise_to(Risk.HIGH, "recursive deletion")
        else:
            raise_to(Risk.MEDIUM, "file deletion")

    if executable == "git":
        sub = args[0] if args else ""
        if sub == "push" and _has_flag(args, "-f", "--force", "--force-with-lease"):
            raise_to(Risk.HIGH, "force-push rewrites remote history")
        elif sub == "reset" and _has_flag(args, "--hard"):
            raise_to(Risk.HIGH, "hard reset discards working tree changes")
        elif sub == "clean" and _has_flag(args, "-f", "-fd", "-fdx", "--force"):
            raise_to(Risk.HIGH, "git clean deletes untracked files")
        elif sub in {"push"}:
            raise_to(Risk.MEDIUM, "publishes to a remote")
        else:
            raise_to(Risk.LOW, "git inspection")

    if executable in {"chmod", "chown", "chgrp"}:
        raise_to(Risk.MEDIUM, "permission change")
    if executable in {"mv", "cp"}:
        raise_to(Risk.LOW, "filesystem move/copy")
    if executable in {"kill", "pkill", "killall"}:
        raise_to(Risk.MEDIUM, "terminates processes")
    if executable in {"curl", "wget", "nc", "netcat", "ssh", "scp", "rsync"}:
        raise_to(Risk.MEDIUM, "network access")
    if executable in {"pip", "pip3", "npm", "pnpm", "yarn", "pkg", "apt", "apt-get"}:
        if any(a in {"install", "add", "update", "upgrade", "remove", "uninstall"} for a in args):
            raise_to(Risk.MEDIUM, "installs or removes software")
    if executable in {"python", "python3", "node", "bash", "sh", "zsh", "ruby", "perl"}:
        raise_to(Risk.MEDIUM, "executes arbitrary code")

    if risk == Risk.SAFE:
        if executable in _READ_ONLY:
            raise_to(Risk.LOW, "read-only command")
        else:
            raise_to(Risk.MEDIUM, "unrecognised command (fail-closed default)")

    return CommandAssessment(
        command=command, executable=executable, risk=risk, reasons=tuple(dict.fromkeys(reasons))
    )


Approver = Callable[[CommandAssessment], bool]


class ApprovalGate:
    """Collects approval decisions. Without an approver everything is denied."""

    def __init__(self, approver: Approver | None = None) -> None:
        self._approver = approver
        self.decisions: list[dict] = []

    def request(self, assessment: CommandAssessment) -> bool:
        if not assessment.requires_approval:
            self.decisions.append(
                {"command": assessment.command, "risk": assessment.risk.label, "approved": True, "auto": True}
            )
            return True
        approved = bool(self._approver(assessment)) if self._approver else False
        self.decisions.append(
            {
                "command": redact(assessment.command),
                "risk": assessment.risk.label,
                "approved": approved,
                "auto": False,
            }
        )
        return approved


class AuditLog:
    """Append-only JSONL audit trail with secrets redacted and 0600 permissions."""

    def __init__(self, path: str | os.PathLike[str]) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, action: str, *, details: Mapping | None = None, risk: str = "low", actor: str = "sigma") -> None:
        record = {
            "at": utc_now(),
            "actor": actor,
            "action": action,
            "risk": risk,
            "details": _redact_obj(dict(details or {})),
        }
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    def tail(self, limit: int = 20) -> list[dict]:
        if not self.path.exists():
            return []
        lines = self.path.read_text(encoding="utf-8").splitlines()[-limit:]
        out = []
        for line in lines:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return out


def _redact_obj(value):
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, Mapping):
        return {k: _redact_obj(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_redact_obj(v) for v in value]
    return value


class PathDenied(PermissionError):
    pass


_SENSITIVE_WRITE_TARGETS = (
    Path.home() / ".ssh",
    Path.home() / ".aws",
    Path.home() / ".config" / "opencode",
    Path("/etc"),
    Path("/system"),
)


class PathPolicy:
    """Confines reads/writes to a workspace root and protects sensitive paths."""

    def __init__(self, root: str | os.PathLike[str], *, allow_outside_read: bool = False) -> None:
        self.root = Path(root).expanduser().resolve()
        self.allow_outside_read = allow_outside_read

    def resolve(self, path: str | os.PathLike[str]) -> Path:
        raw = Path(path).expanduser()
        if not raw.is_absolute():
            raw = self.root / raw
        return raw.resolve()

    def check(self, path: str | os.PathLike[str], *, write: bool = False) -> Path:
        resolved = self.resolve(path)
        inside = resolved == self.root or self.root in resolved.parents
        if not inside:
            if write or not self.allow_outside_read:
                raise PathDenied(f"path outside workspace: {resolved}")
        if write:
            for sensitive in _SENSITIVE_WRITE_TARGETS:
                try:
                    sensitive_resolved = sensitive.resolve()
                except OSError:
                    continue
                if resolved == sensitive_resolved or sensitive_resolved in resolved.parents:
                    raise PathDenied(f"refusing to write to sensitive location: {resolved}")
        return resolved

    def check_many(self, paths: Iterable[str], *, write: bool = False) -> list[Path]:
        return [self.check(p, write=write) for p in paths]
