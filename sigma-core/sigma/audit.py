"""Environment audit: what this machine actually provides.

Read-only and secret-safe: it lists environment variable *names* that look
sensitive, never their values, and probes local inference endpoints without
sending credentials.
"""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import __version__
from .config import SigmaConfig
from .security.secrets import is_sensitive_name
from .util import utc_now

TOOLS = ("git", "python3", "node", "npm", "pnpm", "rg", "zip", "unzip", "sha256sum", "curl", "wget", "opencode")


@dataclass
class AuditItem:
    name: str
    status: str  # available | unavailable | unknown | blocked
    detail: str = ""
    data: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "status": self.status, "detail": self.detail, "data": self.data}


def _run(command: list[str], timeout: float = 5.0) -> str:
    try:
        completed = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, check=False
        )
        return (completed.stdout or completed.stderr).strip().splitlines()[0][:200] if (completed.stdout or completed.stderr) else ""
    except (OSError, subprocess.TimeoutExpired, IndexError):
        return ""


def _memory_mb() -> dict[str, int]:
    info: dict[str, int] = {}
    try:
        for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            key, _, rest = line.partition(":")
            if key in {"MemTotal", "MemAvailable", "SwapTotal", "SwapFree"}:
                info[key] = int(rest.strip().split()[0]) // 1024
    except (OSError, ValueError):
        return {}
    return info


def _probe_local_models(base_url: str, timeout: float) -> AuditItem:
    url = base_url.rstrip("/") + "/models"
    try:
        request = urllib.request.Request(url, method="GET", headers={"Accept": "application/json"})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8", errors="replace"))
        items = data.get("data", data.get("models", [])) if isinstance(data, dict) else []
        names = []
        for item in items:
            if isinstance(item, dict):
                name = item.get("id") or item.get("name") or item.get("model")
                if name:
                    names.append(str(name))
        return AuditItem(
            name=f"local_endpoint:{base_url}",
            status="available",
            detail=f"{len(names)} model(s): {', '.join(names[:8])}" if names else "endpoint reachable, no models listed",
            data={"models": names},
        )
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        return AuditItem(
            name=f"local_endpoint:{base_url}",
            status="unavailable",
            detail=f"{type(exc).__name__}: {str(exc)[:160]}",
        )


def _network_check(url: str, timeout: float) -> AuditItem:
    try:
        request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "sigma-audit"})
        started = time.monotonic()
        with urllib.request.urlopen(request, timeout=timeout) as response:
            code = response.status
        return AuditItem("network", "available", f"HEAD {url} -> {code} ({(time.monotonic() - started) * 1000:.0f} ms)")
    except Exception as exc:  # audit must never crash
        return AuditItem("network", "unavailable", f"{type(exc).__name__}: {str(exc)[:160]}")


def audit_environment(
    config: SigmaConfig,
    *,
    network: bool = False,
    timeout: float = 3.0,
) -> dict[str, Any]:
    items: list[AuditItem] = []

    items.append(
        AuditItem(
            "platform",
            "available",
            f"{platform.system()} {platform.release()} ({platform.machine()}), Python {sys.version.split()[0]}",
            {"system": platform.system(), "release": platform.release(), "machine": platform.machine(), "python": sys.version.split()[0]},
        )
    )
    for tool in TOOLS:
        location = shutil.which(tool)
        items.append(AuditItem(f"tool:{tool}", "available" if location else "unavailable", location or "not on PATH"))
    opencode_version = _run(["opencode", "--version"]) if shutil.which("opencode") else ""
    if opencode_version:
        items.append(AuditItem("opencode", "available", opencode_version))

    usage = shutil.disk_usage(config.home if config.home.exists() else config.workspace)
    items.append(
        AuditItem(
            "disk",
            "available",
            f"{usage.free / (1024**3):.2f} GiB free of {usage.total / (1024**3):.2f} GiB",
            {"free_bytes": usage.free, "total_bytes": usage.total},
        )
    )
    memory = _memory_mb()
    if memory:
        items.append(
            AuditItem(
                "memory",
                "available",
                f"{memory.get('MemAvailable', 0)} MiB available of {memory.get('MemTotal', 0)} MiB",
                memory,
            )
        )

    # Local inference endpoints (no credentials are sent).
    seen: set[str] = set()
    for provider in config.providers.values():
        if provider.kind != "openai_compatible" or not provider.base_url:
            continue
        host = provider.base_url.split("//", 1)[-1].split("/", 1)[0].split(":")[0]
        if host in {"127.0.0.1", "localhost", "::1"} and provider.base_url not in seen:
            seen.add(provider.base_url)
            items.append(_probe_local_models(provider.base_url, timeout))

    skills_dir = config.workspace / ".opencode" / "skills"
    if skills_dir.is_dir():
        count = len(list(skills_dir.glob("*/SKILL.md")))
        items.append(AuditItem("skills:workspace", "available", f"{count} skill(s) in {skills_dir}", {"count": count}))
    else:
        items.append(AuditItem("skills:workspace", "unavailable", f"no skills directory at {skills_dir}"))

    if (config.workspace / ".git").exists():
        branch = _run(["git", "-C", str(config.workspace), "rev-parse", "--abbrev-ref", "HEAD"])
        dirty = _run(["git", "-C", str(config.workspace), "status", "--porcelain"])
        items.append(
            AuditItem(
                "git:workspace",
                "available",
                f"branch {branch or '?'}",
                {"branch": branch, "dirty": bool(dirty)},
            )
        )

    sensitive_names = sorted(name for name in os.environ if is_sensitive_name(name))
    items.append(
        AuditItem(
            "env:credentials",
            "unknown",
            f"{len(sensitive_names)} sensitive-looking variable name(s) present: {', '.join(sensitive_names) or 'none'} (values never read)",
            {"names": sensitive_names},
        )
    )

    if network:
        items.append(_network_check("https://opencode.ai", timeout))

    counts = {"available": 0, "unavailable": 0, "unknown": 0, "blocked": 0}
    for item in items:
        counts[item.status] = counts.get(item.status, 0) + 1
    return {
        "format": "sigma-environment-audit-v1",
        "generated_at": utc_now(),
        "sigma_version": __version__,
        "workspace": str(config.workspace),
        "home": str(config.home),
        "config_source": str(config.source) if config.source else None,
        "summary": counts,
        "items": [item.to_dict() for item in items],
    }


def render_audit(audit: dict[str, Any]) -> str:
    lines = [
        f"SIGMA environment audit - {audit['generated_at']}",
        f"workspace: {audit['workspace']}",
        f"home: {audit['home']}",
        f"summary: " + ", ".join(f"{key}={value}" for key, value in audit["summary"].items()),
        "",
    ]
    for item in audit["items"]:
        lines.append(f"[{item['status']:<11}] {item['name']}: {item['detail']}")
    return "\n".join(lines)
