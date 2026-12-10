#!/usr/bin/env python3
"""Detect the resources available for a model experiment, without torch.

Everything here is read-only and standard-library only, so it also works on a
low-resource Android device. Actual GPU use is decided later by the Heretic
setup; this module only reports what the machine offers.
"""
from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys

GIB = 1024**3


def read_meminfo(text: str) -> int | None:
    """Return MemTotal in bytes from /proc/meminfo-style text, or None."""
    for line in text.splitlines():
        if line.startswith("MemTotal:"):
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                return int(parts[1]) * 1024
    return None


def memory_bytes() -> int | None:
    """Best-effort physical memory in bytes (meminfo, sysconf, macOS sysctl)."""
    try:
        with open("/proc/meminfo", encoding="utf-8") as f:
            value = read_meminfo(f.read())
        if value:
            return value
    except OSError:
        pass
    try:
        pages = os.sysconf("SC_PHYS_PAGES")
        size = os.sysconf("SC_PAGE_SIZE")
        if pages > 0 and size > 0:
            return pages * size
    except (ValueError, OSError):
        pass
    if platform.system() == "Darwin":
        try:
            out = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True, timeout=5)
            if out.returncode == 0:
                return int(out.stdout.strip())
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
    return None


def existing_parent(path: str) -> str:
    p = os.path.abspath(path)
    while not os.path.exists(p):
        parent = os.path.dirname(p)
        if parent == p:
            break
        p = parent
    return p


def disk_free(path: str = ".") -> int:
    return shutil.disk_usage(existing_parent(path)).free


def is_android() -> bool:
    if os.environ.get("ANDROID_ROOT") or os.environ.get("ANDROID_DATA"):
        return True
    return platform.system() == "Linux" and "android" in platform.platform().lower()


def accelerator() -> str:
    """Return 'cuda', 'rocm', 'mps' or 'cpu' using device nodes and platform."""
    if os.path.exists("/dev/nvidia0") or os.path.exists("/dev/nvidiactl"):
        return "cuda"
    if os.path.exists("/dev/kfd"):
        return "rocm"
    if platform.system() == "Darwin" and platform.machine() == "arm64":
        return "mps"
    return "cpu"


def detect(path: str = ".") -> dict:
    mem = memory_bytes()
    free = disk_free(path)
    return {
        "platform": platform.platform(),
        "system": platform.system(),
        "machine": platform.machine(),
        "python": platform.python_version(),
        "android": is_android(),
        "memory_bytes": mem,
        "memory_gib": round(mem / GIB, 2) if mem else None,
        "disk_free_bytes": free,
        "disk_free_gib": round(free / GIB, 2),
        "accelerator": accelerator(),
    }


def main() -> int:
    import json

    print(json.dumps(detect(), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
