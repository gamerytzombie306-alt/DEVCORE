#!/usr/bin/env python3
"""Find local Hugging Face-style model snapshots without downloading anything.

Scans one or more roots for directories containing a ``config.json`` and
reports model type, weight size, shard count, tokenizer presence and
mixture-of-experts / multimodal hints. Read-only: it never downloads, imports
or edits a model.

    python3 discover_local_models.py [ROOT ...] [--json]

Default root: ``models`` relative to the current directory.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

WEIGHT_EXTS = (".safetensors", ".bin", ".gguf", ".pt", ".pth")
TOKENIZER_FILES = (
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.json",
    "merges.txt",
    "spiece.model",
)
MOE_KEYS = (
    "num_experts",
    "num_local_experts",
    "n_routed_experts",
    "moe_intermediate_size",
    "expert_count",
)
MULTIMODAL_KEYS = ("vision_config", "image_token_id", "audio_config", "mm_projector_type")


def inspect_snapshot(path: str) -> dict:
    """Describe one model snapshot directory. Never raises for bad configs."""
    info: dict = {
        "path": os.path.abspath(path),
        "name": os.path.basename(os.path.abspath(path)),
        "model_type": "unknown",
        "architectures": [],
        "mixture_of_experts": False,
        "multimodal": False,
        "weights_bytes": 0,
        "weights_gib": 0.0,
        "weight_files": 0,
        "tokenizer": [],
        "error": None,
    }
    cfg: dict = {}
    try:
        with open(os.path.join(path, "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError) as exc:
        info["error"] = f"cannot read config.json: {exc}"
    if isinstance(cfg, dict):
        info["model_type"] = cfg.get("model_type") or "unknown"
        arch = cfg.get("architectures") or []
        info["architectures"] = arch if isinstance(arch, list) else [str(arch)]
        info["mixture_of_experts"] = any(k in cfg for k in MOE_KEYS)
        info["multimodal"] = any(k in cfg for k in MULTIMODAL_KEYS)

    total = 0
    files = 0
    for root, _dirs, names in os.walk(path):
        for name in names:
            if name.endswith(WEIGHT_EXTS):
                fp = os.path.join(root, name)
                try:
                    total += os.path.getsize(fp)
                    files += 1
                except OSError:
                    pass
    info["weights_bytes"] = total
    info["weights_gib"] = round(total / 1024**3, 2)
    info["weight_files"] = files
    info["tokenizer"] = [f for f in TOKENIZER_FILES if os.path.isfile(os.path.join(path, f))]
    return info


def discover(roots: list[str]) -> list[dict]:
    """Return one entry per snapshot found under any root, deduplicated."""
    found: list[dict] = []
    seen: set[str] = set()
    for root in roots:
        if os.path.isfile(os.path.join(root, "config.json")):
            candidates = [(root, [])]
        elif os.path.isdir(root):
            candidates = os.walk(root)
        else:
            print(f"skip  not a directory: {root}", file=sys.stderr)
            continue
        for dirpath, dirnames, _names in candidates:
            # Do not descend into hidden or VCS directories.
            dirnames[:] = [d for d in dirnames if not d.startswith(".") and d not in ("__pycache__", "node_modules")]
            if not os.path.isfile(os.path.join(dirpath, "config.json")):
                continue
            real = os.path.realpath(dirpath)
            if real in seen:
                dirnames[:] = []
                continue
            seen.add(real)
            found.append(inspect_snapshot(dirpath))
            # A snapshot is a leaf: do not treat nested files as more models.
            dirnames[:] = []
    return found


def print_table(entries: list[dict]) -> None:
    if not entries:
        print("no local model snapshots found")
        return
    header = f"{'MODEL':34} {'TYPE':16} {'GiB':>7} {'SHARDS':>6} {'MoE':>4} {'MM':>3} {'TOK':>3}"
    print(header)
    print("-" * len(header))
    for e in entries:
        print(
            f"{e['name'][:34]:34} {str(e['model_type'])[:16]:16} {e['weights_gib']:7.2f} "
            f"{e['weight_files']:6d} {'yes' if e['mixture_of_experts'] else 'no':>4} "
            f"{'yes' if e['multimodal'] else 'no':>3} {len(e['tokenizer']):3d}"
        )
        if e["error"]:
            print(f"  warning: {e['error']}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="List local model snapshots; never downloads.")
    ap.add_argument("roots", nargs="*", default=["models"], help="directories to scan (default: models)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv)

    entries = discover(args.roots)
    if args.json:
        print(json.dumps(entries, indent=2))
    else:
        print_table(entries)
    return 0


if __name__ == "__main__":
    sys.exit(main())
