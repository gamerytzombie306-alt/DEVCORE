"""Shared helpers for the unlock-plus tests (standard library only)."""
from __future__ import annotations

import contextlib
import io
import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

WEIGHTS = ("model-00001-of-00002.safetensors", "model-00002-of-00002.safetensors")


def make_snapshot(root: Path, model_type: str = "qwen3", weights=WEIGHTS,
                  tokenizer: bool = True, moe: bool = False, name: str = "Qwen3-4B",
                  template: str | None = None) -> Path:
    d = root / name
    d.mkdir(parents=True, exist_ok=True)
    cfg = {"model_type": model_type, "architectures": ["Qwen3ForCausalLM"]}
    if moe:
        cfg["num_experts"] = 8
    (d / "config.json").write_text(json.dumps(cfg))
    if tokenizer:
        (d / "tokenizer.json").write_text("{}")
        tok_cfg = {"padding_side": "right", "eos_token": "<|end|>"}
        if template is not None:
            tok_cfg["chat_template"] = template
        (d / "tokenizer_config.json").write_text(json.dumps(tok_cfg))
    (d / "generation_config.json").write_text(json.dumps({"temperature": 0.6, "top_p": 0.9, "max_new_tokens": 128}))
    for i, w in enumerate(weights):
        (d / w).write_bytes(b"\x00\x01" * (100 + i))
    return d


def quiet():
    out, err = io.StringIO(), io.StringIO()
    return contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), out, err
