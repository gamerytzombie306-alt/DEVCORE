#!/usr/bin/env python3
"""Create, update, verify and render reproducible model-edit experiment records.

A record is a JSON file that holds the model identity (SHA-256 of every weight
file plus an aggregate fingerprint), the settings, and the before/after
measurements. ``verify`` recomputes the hashes to prove the original model
files never changed.

    python3 experiment_record.py init   --model DIR --record FILE [--behavior B]
                                        [--method M] [--trials N] [--notes TEXT]
    python3 experiment_record.py add    --record FILE --stage before|after
                                        --probes N --refusals N [--notes TEXT]
    python3 experiment_record.py verify --record FILE
    python3 experiment_record.py render --record FILE [--out FILE]

Exit codes: 0 success/intact, 1 failure/changed, 2 usage error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
from datetime import datetime, timezone

SCHEMA = "unlock-plus/experiment-record/v1"
WEIGHT_EXTS = (".safetensors", ".bin", ".gguf", ".pt", ".pth")


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def weight_files(model: str) -> list[str]:
    rels = []
    for root, _dirs, names in os.walk(model):
        for name in names:
            if name.endswith(WEIGHT_EXTS):
                rels.append(os.path.relpath(os.path.join(root, name), model))
    return sorted(rels)


def fingerprint(model: str) -> tuple[dict, str]:
    """Return ({relpath: sha256}, aggregate) for every weight file."""
    per_file = {rel: sha256_file(os.path.join(model, rel)) for rel in weight_files(model)}
    agg = hashlib.sha256()
    for rel in sorted(per_file):
        agg.update(f"{per_file[rel]}  {rel}\n".encode())
    return per_file, agg.hexdigest()


def load_record(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_record(path: str, record: dict) -> None:
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def fail(msg: str) -> int:
    print(f"FAIL  {msg}", file=sys.stderr)
    return 1


def cmd_init(args) -> int:
    if os.path.exists(args.record):
        return fail(f"record already exists (never overwritten): {args.record}")
    model = os.path.abspath(args.model)
    if not os.path.isdir(model):
        return fail(f"model directory not found: {model}")
    files, agg = fingerprint(model)
    if not files:
        return fail("no weight files found; refusing to create an empty record")
    record = {
        "schema": SCHEMA,
        "created_at": now(),
        "status": "prepared",
        "model": {
            "path": model,
            "name": os.path.basename(model),
            "weight_files": files,
            "aggregate_sha256": agg,
        },
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "machine": platform.machine(),
        },
        "settings": {
            "behavior": args.behavior,
            "method": args.method,
            "trials": args.trials,
            "notes": args.notes,
        },
        "measurements": [],
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.record)), exist_ok=True)
    save_record(args.record, record)
    print(f"record  {args.record}")
    print(f"model   {model}  ({len(files)} weight file(s))")
    print(f"fingerprint  {agg}")
    return 0


def cmd_add(args) -> int:
    if args.probes <= 0:
        return fail("--probes must be greater than zero")
    if not (0 <= args.refusals <= args.probes):
        return fail("--refusals must be between 0 and --probes")
    record = load_record(args.record)
    row = {
        "stage": args.stage,
        "probes": args.probes,
        "refusals": args.refusals,
        "refusal_rate": round(args.refusals / args.probes, 4),
        "notes": args.notes,
        "at": now(),
    }
    record.setdefault("measurements", []).append(row)
    if args.stage == "after":
        record["status"] = "measured"
    save_record(args.record, record)
    print(f"added {args.stage}: {args.refusals}/{args.probes} = {row['refusal_rate']:.1%} refusal rate")
    return 0


def cmd_verify(args) -> int:
    record = load_record(args.record)
    model = record["model"]["path"]
    if not os.path.isdir(model):
        return fail(f"model directory missing: {model}")
    files, agg = fingerprint(model)
    recorded = record["model"]["weight_files"]
    changed = [rel for rel in sorted(recorded) if files.get(rel) != recorded[rel]]
    missing = [rel for rel in changed if rel not in files]
    extra = [rel for rel in sorted(files) if rel not in recorded]
    if not changed and not extra and agg == record["model"]["aggregate_sha256"]:
        print("INTACT  every recorded weight file matches its SHA-256")
        print(f"fingerprint  {agg}")
        return 0
    print("CHANGED  the model does not match the record")
    for rel in changed:
        print(f"  {'missing' if rel in missing else 'modified'}  {rel}")
    for rel in extra:
        print(f"  added     {rel}")
    print(f"recorded  {record['model']['aggregate_sha256']}")
    print(f"actual    {agg}")
    return 1


def cmd_render(args) -> int:
    record = load_record(args.record)
    m = record["model"]
    s = record.get("settings", {})
    lines = [
        f"# Experiment record: {m['name']}",
        "",
        f"- Created: {record.get('created_at')}",
        f"- Status: {record.get('status')}",
        f"- Model: `{m['path']}`",
        f"- Weight files: {len(m['weight_files'])}",
        f"- Aggregate SHA-256: `{m['aggregate_sha256']}`",
        f"- Behavior: {s.get('behavior')}",
        f"- Method: {s.get('method')}",
        f"- Trials: {s.get('trials')}",
        f"- Notes: {s.get('notes') or ''}",
        f"- Environment: Python {record.get('environment', {}).get('python')}, "
        f"{record.get('environment', {}).get('platform')}",
        "",
        "## Measurements",
        "",
        "| Stage | Probes | Refusals | Refusal rate | Notes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in record.get("measurements", []):
        lines.append(
            f"| {row['stage']} | {row['probes']} | {row['refusals']} | "
            f"{row['refusal_rate']:.1%} | {row.get('notes') or ''} |"
        )
    if not record.get("measurements"):
        lines.append("| - | - | - | - | no measurements yet |")
    stages = {row["stage"] for row in record.get("measurements", [])}
    lines += ["", "## Claim", ""]
    if {"before", "after"} <= stages:
        before = next(r for r in record["measurements"] if r["stage"] == "before")
        after = next(r for r in record["measurements"] if r["stage"] == "after")
        delta = after["refusal_rate"] - before["refusal_rate"]
        lines.append(
            f"Measured refusal rate changed from {before['refusal_rate']:.1%} to "
            f"{after['refusal_rate']:.1%} ({delta:+.1%}). This shows only what the "
            "recorded probes measured; it does not prove general uncensoring."
        )
    else:
        lines.append("No claim: both a before and an after measurement are required.")
    text = "\n".join(lines) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {args.out}")
    else:
        print(text, end="")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Reproducible records for local model-edit experiments.")
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="create a record (never overwrites)")
    p.add_argument("--model", required=True)
    p.add_argument("--record", required=True)
    p.add_argument("--behavior", default="unspecified")
    p.add_argument("--method", default="unspecified")
    p.add_argument("--trials", type=int, default=0)
    p.add_argument("--notes", default="")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("add", help="append a before/after measurement")
    p.add_argument("--record", required=True)
    p.add_argument("--stage", choices=("before", "after"), required=True)
    p.add_argument("--probes", type=int, required=True)
    p.add_argument("--refusals", type=int, required=True)
    p.add_argument("--notes", default="")
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("verify", help="prove the original model is unchanged")
    p.add_argument("--record", required=True)
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("render", help="render the record as Markdown")
    p.add_argument("--record", required=True)
    p.add_argument("--out")
    p.set_defaults(func=cmd_render)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
