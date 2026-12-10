#!/usr/bin/env python3
"""Check the local model-lab environment.

Reports Python version, PyTorch availability/version, CUDA/ROCm GPU detection,
and whether the `heretic` CLI is on PATH. Read-only: nothing is installed,
downloaded, or executed.
"""
from __future__ import annotations

import importlib.util
import shutil
import sys

PY_MINOR_OK = (3, 10)


def check_python() -> tuple[str, str]:
    v = sys.version_info
    if (v.major, v.minor) >= PY_MINOR_OK:
        return "ok", f"Python {v.major}.{v.minor}.{v.micro}"
    return "fail", f"Python {v.major}.{v.minor}.{v.micro} (requires >= 3.10)"


def check_torch() -> tuple[str, str]:
    if importlib.util.find_spec("torch") is None:
        return "fail", "torch not installed"
    import torch  # type: ignore
    major = torch.__version__.split("+")[0]
    if tuple(int(p) for p in major.split(".")[:2]) >= (2, 6):
        return "ok", f"torch {major}"
    return "warn", f"torch {major} (requires >= 2.6)"


def check_gpu() -> tuple[str, str]:
    try:
        import torch
        if torch.cuda.is_available():
            return "ok", f"CUDA available ({torch.cuda.get_device_count()} device(s))"
        if hasattr(torch.backends, "rocm"):
            return "ok", "ROCm available"
        return "fail", "no CUDA/ROCm detected"
    except ImportError:
        return "fail", "torch not installed; cannot detect GPU"


def check_heretic_cli() -> tuple[str, str]:
    path = shutil.which("heretic")
    if path:
        return "ok", path
    return "fail", "heretic CLI not found (pip install -U heretic-llm)"


def main() -> int:
    results = []
    for name, check in (
        ("python", check_python),
        ("torch", check_torch),
        ("gpu", check_gpu),
        ("heretic_cli", check_heretic_cli),
    ):
        status, detail = check()
        results.append((name, status, detail))
        print(f"{status:4s} {name:10s} {detail}")
    return 0 if all(s == "ok" for _, s, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
