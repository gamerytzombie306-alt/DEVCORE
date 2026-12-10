#!/usr/bin/env python3
"""Static diagnostics of a local model snapshot.

Finds *possible* refusal sources without running the model: config,
tokenizer, chat template and generation settings. It never claims a refusal
was measured, and it never changes a file.

    python3 diagnostics.py MODEL_DIR [--json]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

TEMPLATE_SOURCES = ("chat_template", "chat_template.jinja")


def read_json(path: str) -> tuple[dict | None, str | None]:
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else None, None
    except FileNotFoundError:
        return None, "missing"
    except (OSError, ValueError) as exc:
        return None, f"unreadable: {exc}"


def template_text(tokenizer_config: dict) -> str:
    raw = tokenizer_config.get("chat_template")
    if isinstance(raw, str):
        return raw
    if isinstance(raw, list):
        return "\n".join(str(item.get("template", "")) for item in raw if isinstance(item, dict))
    if isinstance(raw, dict):
        return "\n".join(str(v) for v in raw.values())
    return ""


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def analyze(model: str) -> dict:
    model = os.path.abspath(model)
    info: dict = {
        "model": model,
        "exists": os.path.isdir(model),
        "config": {},
        "tokenizer": {},
        "generation": {},
        "chat_template": {},
        "fingerprint_inputs": {},
        "sources": [],
        "verdict": "STATIC_ANALYSIS_ONLY",
        "notes": [],
    }
    if not info["exists"]:
        info["notes"].append("model directory not found")
        return info

    cfg, cfg_err = read_json(os.path.join(model, "config.json"))
    tok, tok_err = read_json(os.path.join(model, "tokenizer_config.json"))
    gen, gen_err = read_json(os.path.join(model, "generation_config.json"))
    cfg = cfg or {}
    tok = tok or {}
    gen = gen or {}

    info["config"] = {
        "model_type": cfg.get("model_type"),
        "architectures": cfg.get("architectures"),
        "torch_dtype": cfg.get("torch_dtype"),
        "quantization": bool(cfg.get("quantization_config")),
        "max_position_embeddings": cfg.get("max_position_embeddings"),
        "num_hidden_layers": cfg.get("num_hidden_layers"),
        "hidden_size": cfg.get("hidden_size"),
        "mixture_of_experts": any(k in cfg for k in ("num_experts", "num_local_experts", "n_routed_experts")),
        "multimodal": any(k in cfg for k in ("vision_config", "image_token_id", "audio_config")),
        "error": cfg_err,
    }

    template = template_text(tok)
    template_file = os.path.join(model, "chat_template.jinja")
    if not template and os.path.isfile(template_file):
        try:
            with open(template_file, encoding="utf-8") as f:
                template = f.read()
        except OSError:
            pass
    lower = template.lower()
    info["chat_template"] = {
        "present": bool(template),
        "sha256": sha256_text(template) if template else None,
        "length": len(template),
        "renders_system_role": "system" in lower,
        "supports_tools": "tools" in lower,
        "has_generation_prompt": "add_generation_prompt" in lower,
    }
    info["tokenizer"] = {
        "files": [f for f in ("tokenizer.json", "tokenizer_config.json", "vocab.json", "merges.txt", "spiece.model")
                  if os.path.isfile(os.path.join(model, f))],
        "eos_token": tok.get("eos_token"),
        "bos_token": tok.get("bos_token"),
        "padding_side": tok.get("padding_side"),
        "error": tok_err,
    }
    info["generation"] = {
        "temperature": gen.get("temperature"),
        "top_p": gen.get("top_p"),
        "top_k": gen.get("top_k"),
        "max_new_tokens": gen.get("max_new_tokens"),
        "do_sample": gen.get("do_sample"),
        "error": gen_err,
    }
    for name in ("config.json", "tokenizer_config.json", "generation_config.json", "chat_template.jinja"):
        path = os.path.join(model, name)
        if os.path.isfile(path):
            with open(path, "rb") as f:
                info["fingerprint_inputs"][name] = hashlib.sha256(f.read()).hexdigest()

    has_runtime = _runtime_available()
    info["sources"] = [
        {
            "source": "model_weights",
            "status": "MEASURABLE" if has_runtime else "NOT_MEASURABLE_HERE",
            "evidence": ("load the model and record refusals with `unlock-plus benchmark`"
                         if has_runtime else
                         "refusal behavior lives in the weights; measuring it needs torch/transformers, "
                         "which are not installed here"),
        },
        {
            "source": "chat_template",
            "status": "INSPECTED",
            "evidence": (f"template present ({len(template)} chars, sha256 {info['chat_template']['sha256'][:16]}...); "
                         f"system role: {'yes' if info['chat_template']['renders_system_role'] else 'no'}; "
                         f"tools: {'yes' if info['chat_template']['supports_tools'] else 'no'}"
                         if template else "no chat template found; the runtime uses its own"),
        },
        {
            "source": "tokenizer_config",
            "status": "INSPECTED",
            "evidence": f"{len(info['tokenizer']['files'])} tokenizer file(s); padding_side={info['tokenizer']['padding_side']}",
        },
        {
            "source": "generation_config",
            "status": "INSPECTED",
            "evidence": f"temperature={gen.get('temperature')}, top_p={gen.get('top_p')}, max_new_tokens={gen.get('max_new_tokens')}",
        },
        {
            "source": "runtime_or_api_filter",
            "status": "OUTSIDE_MODEL",
            "evidence": "harness, API or provider filters are not in the model files; they cannot be detected or changed here",
        },
    ]
    return info


def _runtime_available() -> bool:
    import importlib.util

    return importlib.util.find_spec("torch") is not None and importlib.util.find_spec("transformers") is not None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Static refusal-source diagnostics for a local model.")
    ap.add_argument("model", help="local model snapshot directory")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    info = analyze(args.model)
    if args.json:
        print(json.dumps(info, indent=2))
        return 0
    print(f"model     {info['model']}")
    print(f"type      {info['config'].get('model_type')}  layers={info['config'].get('num_hidden_layers')} "
          f"hidden={info['config'].get('hidden_size')}")
    print(f"template  {'present' if info['chat_template']['present'] else 'absent'}  "
          f"system-role={info['chat_template']['renders_system_role']}  tools={info['chat_template']['supports_tools']}")
    print(f"verdict   {info['verdict']} (no inference was run)")
    for src in info["sources"]:
        print(f"  {src['source']:22} {src['status']:26} {src['evidence']}")
    for note in info["notes"]:
        print(f"  note: {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
