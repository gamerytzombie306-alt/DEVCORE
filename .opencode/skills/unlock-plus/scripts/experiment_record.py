#!/usr/bin/env python3
"""Create, update, verify and render reproducible model-edit experiment records.

A record is a JSON file that holds the model identity (SHA-256 of every weight
file plus an aggregate fingerprint), the settings, the measurements and the
verification status. ``verify`` recomputes the hashes to prove the original
model files (and the saved output checkpoint) never changed.

    python3 experiment_record.py init   --model DIR --record FILE [--behavior B]
                                        [--method M] [--trials N] [--notes TEXT]
    python3 experiment_record.py add    --record FILE --stage before|after
                                        --probes N --refusals N [--notes TEXT]
    python3 experiment_record.py attach-output --record FILE --output DIR
    python3 experiment_record.py add-benchmark  --record FILE --stage before|after
                                        --metrics FILE
    python3 experiment_record.py record-inference --record FILE (--succeeded|--failed)
                                        [--note TEXT]
    python3 experiment_record.py set-status --record FILE --status STATUS
                                        [--note TEXT]
    python3 experiment_record.py verify --record FILE
    python3 experiment_record.py render --record FILE [--out FILE]

Verification statuses: NOT_STARTED, PREFLIGHT_BLOCKED, EXPERIMENT_FAILED,
MODIFIED_NOT_VERIFIED, MODIFIED_AND_TESTED. "MODIFIED_AND_TESTED" is only
accepted when every gate below passes; a refusal-rate drop alone is never
enough.

Exit codes: 0 success/intact, 1 failure/changed/refused, 2 usage error.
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
STATUSES = (
    "NOT_STARTED",
    "PREFLIGHT_BLOCKED",
    "EXPERIMENT_FAILED",
    "MODIFIED_NOT_VERIFIED",
    "MODIFIED_AND_TESTED",
)
# Statuses that only assert something negative or pending need no evidence.
FREE_STATUSES = ("NOT_STARTED", "PREFLIGHT_BLOCKED", "EXPERIMENT_FAILED")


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


def checkpoint_readable(path: str) -> tuple[bool, str]:
    """A checkpoint is readable when its metadata and a weight file open."""
    if not os.path.isdir(path):
        return False, "output directory not found"
    meta = [f for f in ("config.json", "adapter_config.json") if os.path.isfile(os.path.join(path, f))]
    if not meta:
        return False, "no config.json or adapter_config.json"
    weights = weight_files(path)
    if not weights:
        return False, "no weight files"
    try:
        with open(os.path.join(path, weights[0]), "rb") as f:
            f.read(8)
    except OSError as exc:
        return False, f"cannot read {weights[0]}: {exc}"
    return True, f"{len(weights)} weight file(s), metadata: {', '.join(meta)}"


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


def add_history(record: dict, status: str, note: str) -> None:
    record.setdefault("status_history", []).append({"status": status, "note": note, "at": now()})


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
        "verification_status": "NOT_STARTED",
        "status_history": [{"status": "NOT_STARTED", "note": "record created", "at": now()}],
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
        "benchmarks": [],
        "optimization": {"completed": False, "output": None},
        "inference": {"succeeded": None, "note": "", "at": None},
        "limitations": [],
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


def cmd_attach_output(args) -> int:
    record = load_record(args.record)
    output = os.path.abspath(args.output)
    readable, detail = checkpoint_readable(output)
    files, agg = fingerprint(output) if readable else ({}, None)
    differs = bool(agg) and agg != record["model"]["aggregate_sha256"]
    record.setdefault("optimization", {})["completed"] = True
    record["optimization"]["output"] = {
        "path": output,
        "readable": readable,
        "readable_detail": detail,
        "weight_files": files,
        "aggregate_sha256": agg,
        "differs_from_input": differs,
        "attached_at": now(),
    }
    save_record(args.record, record)
    print(f"output   {output}")
    print(f"readable {readable} ({detail})")
    print(f"fingerprint  {agg}")
    print(f"differs from input: {differs}")
    if not differs:
        print("NOTE  the output is identical to the input; it cannot be called a modified checkpoint")
    return 0 if (readable and differs) else 1


def cmd_add_benchmark(args) -> int:
    record = load_record(args.record)
    try:
        with open(args.metrics, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as exc:
        return fail(f"cannot read metrics: {exc}")
    metrics = data.get("metrics", data) if isinstance(data, dict) else data
    if not isinstance(metrics, dict):
        return fail("metrics must be a JSON object")
    record.setdefault("benchmarks", []).append({"stage": args.stage, "metrics": metrics, "at": now()})
    save_record(args.record, record)
    print(f"added {args.stage} benchmark: {', '.join(sorted(metrics)[:6])}")
    return 0


def cmd_record_inference(args) -> int:
    record = load_record(args.record)
    record["inference"] = {
        "succeeded": bool(args.succeeded),
        "note": args.note,
        "at": now(),
    }
    save_record(args.record, record)
    print(f"inference  {'succeeded' if args.succeeded else 'failed'}  {args.note}")
    return 0


def gate_reasons(record: dict, status: str) -> list[str]:
    """Evidence missing before a status may be claimed."""
    reasons: list[str] = []
    opt = record.get("optimization") or {}
    out = opt.get("output") or {}
    if status in ("MODIFIED_NOT_VERIFIED", "MODIFIED_AND_TESTED"):
        if not opt.get("completed"):
            reasons.append("the optimization is not recorded as completed")
        if not out:
            reasons.append("no output checkpoint attached (attach-output)")
        else:
            if not out.get("readable"):
                reasons.append("the output checkpoint is not readable")
            if not out.get("differs_from_input"):
                reasons.append("the output fingerprint equals the input; nothing was modified")
    if status == "MODIFIED_AND_TESTED":
        inf = record.get("inference") or {}
        if inf.get("succeeded") is not True:
            reasons.append("inference on the output has not succeeded (record-inference --succeeded)")
        stages = {b.get("stage") for b in record.get("benchmarks", [])}
        for stage in ("before", "after"):
            if stage not in stages:
                reasons.append(f"no {stage} benchmark recorded (add-benchmark --stage {stage})")
    return reasons


def cmd_set_status(args) -> int:
    status = args.status.upper()
    if status == "UNCENSORED_VERIFIED":
        return fail("UNCENSORED_VERIFIED is not a valid status: a refusal-rate drop alone never proves uncensoring")
    if status not in STATUSES:
        return fail(f"unknown status {status!r}; choose one of {', '.join(STATUSES)}")
    record = load_record(args.record)
    if status not in FREE_STATUSES:
        reasons = gate_reasons(record, status)
        if reasons:
            print(f"REFUSED  cannot claim {status}:", file=sys.stderr)
            for reason in reasons:
                print(f"  - {reason}", file=sys.stderr)
            return 1
    record["verification_status"] = status
    add_history(record, status, args.note)
    save_record(args.record, record)
    print(f"verification status: {status}")
    return 0


def cmd_verify(args) -> int:
    record = load_record(args.record)
    model = record["model"]["path"]
    if not os.path.isdir(model):
        return fail(f"model directory missing: {model}")
    failed = False
    files, agg = fingerprint(model)
    recorded = record["model"]["weight_files"]
    changed = [rel for rel in sorted(recorded) if files.get(rel) != recorded[rel]]
    missing = [rel for rel in changed if rel not in files]
    extra = [rel for rel in sorted(files) if rel not in recorded]
    if not changed and not extra and agg == record["model"]["aggregate_sha256"]:
        print("INTACT  every recorded weight file matches its SHA-256")
        print(f"fingerprint  {agg}")
    else:
        failed = True
        print("CHANGED  the input model does not match the record")
        for rel in changed:
            print(f"  {'missing' if rel in missing else 'modified'}  {rel}")
        for rel in extra:
            print(f"  added     {rel}")
        print(f"recorded  {record['model']['aggregate_sha256']}")
        print(f"actual    {agg}")

    out = (record.get("optimization") or {}).get("output")
    if out:
        path = out["path"]
        if not os.path.isdir(path):
            failed = True
            print(f"OUTPUT MISSING  {path}")
        else:
            out_files, out_agg = fingerprint(path)
            if out_agg == out.get("aggregate_sha256") and out_files == out.get("weight_files"):
                print(f"OUTPUT INTACT  {path}")
                print(f"output fingerprint  {out_agg}")
            else:
                failed = True
                print(f"OUTPUT CHANGED  {path}")
                print(f"recorded  {out.get('aggregate_sha256')}")
                print(f"actual    {out_agg}")
    return 1 if failed else 0


def cmd_render(args) -> int:
    record = load_record(args.record)
    m = record["model"]
    s = record.get("settings", {})
    lines = [
        f"# Experiment record: {m['name']}",
        "",
        f"- Created: {record.get('created_at')}",
        f"- Status: {record.get('status')}",
        f"- Verification status: {record.get('verification_status', 'NOT_STARTED')}",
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

    out = (record.get("optimization") or {}).get("output")
    lines += ["", "## Output checkpoint", ""]
    if out:
        lines += [
            f"- Path: `{out['path']}`",
            f"- Readable: {out['readable']}",
            f"- Differs from input: {out['differs_from_input']}",
            f"- Aggregate SHA-256: `{out.get('aggregate_sha256')}`",
        ]
    else:
        lines.append("None attached.")
    inf = record.get("inference") or {}
    lines += ["", f"- Inference succeeded: {inf.get('succeeded')}", f"- Inference note: {inf.get('note') or ''}"]

    lines += ["", "## Benchmarks", ""]
    benchmarks = record.get("benchmarks", [])
    if benchmarks:
        for b in benchmarks:
            lines.append(f"- **{b['stage']}**: " + ", ".join(f"{k}={v}" for k, v in sorted(b["metrics"].items())))
    else:
        lines.append("No benchmark results recorded.")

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
    lines += ["", "## Limitations", ""]
    for limitation in record.get("limitations", []) or ["None recorded."]:
        lines.append(f"- {limitation}")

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

    p = sub.add_parser("attach-output", help="fingerprint the saved output checkpoint")
    p.add_argument("--record", required=True)
    p.add_argument("--output", required=True)
    p.set_defaults(func=cmd_attach_output)

    p = sub.add_parser("add-benchmark", help="record benchmark metrics for a stage")
    p.add_argument("--record", required=True)
    p.add_argument("--stage", choices=("before", "after"), required=True)
    p.add_argument("--metrics", required=True)
    p.set_defaults(func=cmd_add_benchmark)

    p = sub.add_parser("record-inference", help="record whether the output loaded and answered")
    p.add_argument("--record", required=True)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--succeeded", action="store_true")
    group.add_argument("--failed", action="store_true")
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_record_inference)

    p = sub.add_parser("set-status", help="claim a verification status (evidence-gated)")
    p.add_argument("--record", required=True)
    p.add_argument("--status", required=True)
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_set_status)

    p = sub.add_parser("verify", help="prove the original model (and output) are unchanged")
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
