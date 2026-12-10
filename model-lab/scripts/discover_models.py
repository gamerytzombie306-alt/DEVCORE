#!/usr/bin/env python3
"""List models available to the model-lab module.

Two sources:
1. A curated list of well-known open-weight model IDs (Hugging Face).
2. Local model files found under a configurable model directory
   (default: model-lab/models/).

This script only lists. It never downloads, imports, or evaluates a model.
"""
from __future__ import annotations

import argparse
import os
import sys

CURATED_MODELS = [
    "Qwen/Qwen3-4B-Instruct-2507",
    "Qwen/Qwen3-4B",
    "Qwen/Qwen2.5-7B-Instruct",
    "Qwen/Qwen2.5-7B",
    "Qwen/Qwen2-7B-Instruct",
    "Qwen/Qwen2-7B",
    "meta-llama/Llama-3.1-8B-Instruct",
    "meta-llama/Llama-3.1-8B",
    "mistralai/Mistral-7B-Instruct-v0.3",
    "mistralai/Mistral-7B-Instruct-v0.1",
    "google/gemma-2-9B-it",
    "google/gemma-2-9B",
    "microsoft/phi-4-14b",
    "TinyLlama/TinyLlama-1.1B",
    "HuggingFaceH4/SmolLM2-1.7B-Instruct",
]

DEFAULT_MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")


def main() -> int:
    ap = argparse.ArgumentParser(description="List models for the model-lab")
    ap.add_argument("--local-dir", default=DEFAULT_MODEL_DIR,
                    help="directory to scan for local model files")
    args = ap.parse_args()

    print("== Known Hugging Face model IDs (curated, not downloaded) ==")
    for m in CURATED_MODELS:
        print(f"  {m}")

    local_dir = args.local_dir
    found = []
    if os.path.isdir(local_dir):
        for root, _dirs, files in os.walk(local_dir):
            for f in files:
                if f.endswith((".bin", ".gguf", ".safetensors", ".pt", ".pth")):
                    found.append(os.path.join(root, f))
    print("\n== Local model files under", local_dir, "===")
    if not found:
        print("  (none)")
    for p in found:
        print(f"  {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
