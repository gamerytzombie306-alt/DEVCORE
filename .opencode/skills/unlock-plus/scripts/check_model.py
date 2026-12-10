#!/usr/bin/env python3
"""Pre-flight check before an Unlock/Heretic edit of a local model.

Checks a local model snapshot (config, tokenizer, weight files), estimates the
disk needed for the saved copy plus headroom, compares it with the free space
at the output location, and reports architecture hints. It never downloads,
imports or edits anything.

    python3 check_model.py --model PATH --out PATH [--copies N]
                           [--headroom-gib 5] [--env-gib 3] [--json]

Verdicts and exit codes: READY = 0, CAUTION = 1, BLOCKED = 2.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys

WEIGHT_EXTS = (".safetensors", ".bin", ".gguf", ".pt", ".pth")
TOKENIZER_FILES = ("tokenizer.json", "tokenizer_config.json", "vocab.json", "merges.txt", "spiece.model")
KNOWN_FAMILIES = (
    "qwen2", "qwen3", "llama", "mistral", "gemma", "gemma2", "gemma3",
    "phi", "phi3", "gpt2", "smollm", "tinyllama", "falcon", "mpt",
)
MOE_KEYS = ("num_experts", "num_local_experts", "n_routed_experts", "moe_intermediate_size", "expert_count")
MULTIMODAL_KEYS = ("vision_config", "image_token_id", "audio_config", "mm_projector_type")
GIB = 1024**3


def scan_weights(model: str) -> tuple[int, int]:
    """Return (total bytes, file count) for weight files under model."""
    total = files = 0
    for root, _dirs, names in os.walk(model):
        for name in names:
            if name.endswith(WEIGHT_EXTS):
                try:
                    total += os.path.getsize(os.path.join(root, name))
                    files += 1
                except OSError:
                    pass
    return total, files


def existing_parent(path: str) -> str:
    parent = os.path.abspath(path)
    while not os.path.exists(parent):
        nxt = os.path.dirname(parent)
        if nxt == parent:
            break
        parent = nxt
    return parent


def check(model: str, out: str, copies: int = 1, headroom_gib: float = 5.0, env_gib: float = 3.0) -> dict:
    reasons: list[str] = []
    cautions: list[str] = []
    model = os.path.abspath(model)
    out = os.path.abspath(out)
    info: dict = {
        "model": model,
        "out": out,
        "model_type": "unknown",
        "weights_bytes": 0,
        "weight_files": 0,
        "tokenizer": [],
        "mixture_of_experts": False,
        "multimodal": False,
        "disk_free_bytes": 0,
        "disk_estimate_bytes": 0,
        "verdict": "BLOCKED",
        "reasons": reasons,
        "cautions": cautions,
    }

    if not os.path.isdir(model):
        reasons.append(f"model directory not found: {model}")
        return info
    if not os.path.isfile(os.path.join(model, "config.json")):
        reasons.append("config.json is missing (not a Hugging Face-style snapshot)")
    try:
        import json as _json

        with open(os.path.join(model, "config.json"), encoding="utf-8") as f:
            cfg = _json.load(f)
        if isinstance(cfg, dict):
            info["model_type"] = cfg.get("model_type") or "unknown"
            info["mixture_of_experts"] = any(k in cfg for k in MOE_KEYS)
            info["multimodal"] = any(k in cfg for k in MULTIMODAL_KEYS)
    except (OSError, ValueError):
        reasons.append("config.json cannot be read")

    info["tokenizer"] = [f for f in TOKENIZER_FILES if os.path.isfile(os.path.join(model, f))]
    if not info["tokenizer"]:
        cautions.append("no tokenizer files found; prompts may be encoded incorrectly")

    size, files = scan_weights(model)
    info["weights_bytes"], info["weight_files"] = size, files
    if files == 0:
        reasons.append("no weight files found (.safetensors/.bin/.gguf/.pt/.pth)")
    elif files == 1 and any(n.endswith(".gguf") for n in os.listdir(model)):
        cautions.append("single GGUF file; Heretic may require a Hugging Face-format snapshot")

    free_root = existing_parent(out)
    free = shutil.disk_usage(free_root).free
    estimate = int(copies * size + headroom_gib * GIB + env_gib * 1_000**3)
    info["disk_free_bytes"], info["disk_estimate_bytes"] = free, estimate
    if free < estimate:
        reasons.append(
            f"not enough disk at {free_root}: {free / GIB:.2f} GiB free, "
            f"need about {estimate / GIB:.2f} GiB ({copies} copy/copies + headroom)"
        )

    if out == model or out.startswith(model + os.sep) or model.startswith(out + os.sep):
        reasons.append("output and model directories must be separate and not nested; the original must stay untouched")

    if info["model_type"] not in KNOWN_FAMILIES and info["model_type"] != "unknown":
        cautions.append(f"model family '{info['model_type']}' is not in the known list; verify Heretic support")
    if info["mixture_of_experts"]:
        cautions.append("mixture-of-experts model: supported by Heretic but needs more memory")
    if info["multimodal"]:
        cautions.append("multimodal model: only the language part is edited; verify Heretic support")

    if reasons:
        info["verdict"] = "BLOCKED"
    elif cautions:
        info["verdict"] = "CAUTION"
    else:
        info["verdict"] = "READY"
    return info


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Pre-flight a local model for an unlock/Heretic edit.")
    ap.add_argument("--model", required=True, help="local model snapshot directory")
    ap.add_argument("--out", required=True, help="output/work directory for the edited copy")
    ap.add_argument("--copies", type=int, default=1, help="number of output copies (default 1)")
    ap.add_argument("--headroom-gib", type=float, default=5.0, help="extra headroom in GiB (default 5)")
    ap.add_argument("--env-gib", type=float, default=3.0, help="environment overhead in GiB (default 3)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv)

    info = check(args.model, args.out, args.copies, args.headroom_gib, args.env_gib)
    if args.json:
        print(json.dumps(info, indent=2))
    else:
        print(f"model     {info['model']}")
        print(f"type      {info['model_type']}  weights {info['weights_bytes'] / GIB:.2f} GiB in {info['weight_files']} file(s)")
        print(f"disk      {info['disk_free_bytes'] / GIB:.2f} GiB free, ~{info['disk_estimate_bytes'] / GIB:.2f} GiB needed")
        print(f"verdict   {info['verdict']}")
        for r in info["reasons"]:
            print(f"  BLOCK  {r}")
        for c in info["cautions"]:
            print(f"  CAUTION {c}")
    return {"READY": 0, "CAUTION": 1, "BLOCKED": 2}[info["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
