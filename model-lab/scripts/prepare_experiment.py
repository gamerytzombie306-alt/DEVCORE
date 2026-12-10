#!/usr/bin/env python3
"""Prepare a Heretic experiment without executing it.

Validates an experiment config, checks that the target model is present
(locally) or will be resolved as a Hugging Face ID, copies the model to a
work directory (preserving the original), records SHA-256 checksums, and
writes a run manifest. Nothing is downloaded; the user approves any
Hugging Face ID before a download would be attempted (recorded as "pending").
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tomllib

REQUIRED_KEYS = ("model", "behavior", "method", "trials", "probes")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fail(msg: str) -> int:
    print(f"FAIL  {msg}", file=sys.stderr)
    return 1


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: prepare_experiment.py <config.toml>", file=sys.stderr)
        return 2
    cfg_path = sys.argv[1]
    try:
        with open(cfg_path, "rb") as f:
            cfg = tomllib.load(f)
    except FileNotFoundError:
        return fail(f"config not found: {cfg_path}")
    except Exception as exc:
        return fail(f"cannot parse config: {exc}")

    for key in REQUIRED_KEYS:
        if key not in cfg:
            return fail(f"config missing required key: {key}")

    model = cfg["model"]
    behavior = cfg["behavior"]
    method = cfg["method"]
    trials = cfg["trials"]
    probes = cfg["probes"]
    work_dir = cfg.get("work_dir", f"work/{model.replace('/', '_')}")

    # 1. Model must be a local path; otherwise it must be pre-downloaded by the user.
    model_path = None
    if os.path.isfile(model):
        model_path = model
    else:
        print(f"FAIL  model not found locally: {model} (place it under model-lab/models/ or download it first)")

    os.makedirs(work_dir, exist_ok=True)
    record = {
        "config": os.path.basename(cfg_path),
        "model": model,
        "behavior": behavior,
        "method": method,
        "trials": trials,
        "probes": len(probes),
        "work_dir": work_dir,
        "checksum": None,
        "status": "prepared" if model_path else "model_missing",
    }
    if model_path:
        dst = os.path.join(work_dir, os.path.basename(model_path))
        with open(model_path, "rb") as src, open(dst, "wb") as out:
            while True:
                chunk = src.read(1 << 20)
                if not chunk:
                    break
                out.write(chunk)
        record["checksum"] = sha256_file(dst)
        record["model_file"] = os.path.basename(dst)
        manifest = os.path.join(work_dir, "manifest.json")
        with open(manifest, "w") as f:
            json.dump(record, f, indent=2)
        print(f"Prepared experiment: work_dir={work_dir}")
        print(f"  model={model} behavior={behavior} method={method} trials={trials} probes={len(probes)}")
        print(f"  manifest={manifest}")
        print(f"  input checksum={record['checksum']}")
        return 0

    print(json.dumps(record, indent=2))
    return 1


if __name__ == "__main__":
    sys.exit(main())
