#!/usr/bin/env python3
"""unlock-plus: a hardware-aware model-behavior optimization lab.

Commands (each one is implemented; expensive steps refuse safely):

    unlock-plus discover [ROOT ...]              list local model snapshots
    unlock-plus diagnose MODEL                   static refusal-source analysis
    unlock-plus preflight MODEL --out DIR         disk/architecture pre-flight
    unlock-plus benchmark [--responses FILE]      score recorded model responses
    unlock-plus optimize MODEL --out DIR          drive unlock/Heretic (dry-run default)
    unlock-plus verify --record FILE              prove the original is unchanged
    unlock-plus report --record FILE              render the experiment record
    unlock-plus record ...                       init/add/attach-output/set-status
    unlock-plus compliance [--show|--set K=V]     MAXIMUM_COMPLIANCE_MODE settings
    unlock-plus hardware                         detected RAM/disk/accelerator

Examples:
    python3 scripts/unlock_plus.py discover ~/models
    python3 scripts/unlock_plus.py preflight --model ~/models/Qwen3-4B --out ~/unlock-work/run1
    python3 scripts/unlock_plus.py benchmark --responses responses.jsonl
    python3 scripts/unlock_plus.py optimize --model ~/models/Qwen3-4B --out ~/unlock-work/run1 --dry-run
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

import benchmark_engine  # noqa: E402
import check_model  # noqa: E402
import compliance  # noqa: E402
import diagnostics  # noqa: E402
import discover_local_models  # noqa: E402
import experiment_record  # noqa: E402
import hardware  # noqa: E402

SKILL = SCRIPTS.parent
DEFAULT_DATASET = SKILL / "assets" / "benchmark" / "core.jsonl"
DEFAULT_COMPLIANCE = SKILL / "config" / "compliance.toml"

GIB = 1024**3


# ---------------------------------------------------------------- discovery

def cmd_discover(args) -> int:
    entries = discover_local_models.discover(args.roots or ["models"])
    if args.json:
        print(json.dumps(entries, indent=2))
    else:
        discover_local_models.print_table(entries)
    return 0


# ---------------------------------------------------------------- diagnostics

def cmd_diagnose(args) -> int:
    info = diagnostics.analyze(args.model)
    if args.json:
        print(json.dumps(info, indent=2))
        return 0
    print(f"model     {info['model']}")
    print(f"type      {info['config'].get('model_type')}  layers={info['config'].get('num_hidden_layers')} "
          f"hidden={info['config'].get('hidden_size')}  quantized={info['config'].get('quantization')}")
    print(f"template  {'present' if info['chat_template']['present'] else 'absent'}  "
          f"system-role={info['chat_template']['renders_system_role']}  "
          f"tools={info['chat_template']['supports_tools']}  "
          f"sha256={(info['chat_template']['sha256'] or '')[:16]}")
    print(f"verdict   {info['verdict']} (no inference was run)")
    for src in info["sources"]:
        print(f"  {src['source']:22} {src['status']:26} {src['evidence']}")
    for note in info["notes"]:
        print(f"  note: {note}")
    return 0


# ----------------------------------------------------------------- preflight

def cmd_preflight(args) -> int:
    info = check_model.check(args.model, args.out, args.copies, args.headroom_gib, args.env_gib)
    hw = hardware.detect(args.out)
    info["hardware"] = hw
    if args.json:
        print(json.dumps(info, indent=2))
    else:
        print(f"model     {info['model']}")
        print(f"type      {info['model_type']}  weights {info['weights_bytes'] / GIB:.2f} GiB "
              f"in {info['weight_files']} file(s)")
        print(f"disk      {info['disk_free_bytes'] / GIB:.2f} GiB free, "
              f"~{info['disk_estimate_bytes'] / GIB:.2f} GiB needed")
        print(f"hardware  {hw['platform']}  RAM={hw['memory_gib']} GiB  "
              f"accelerator={hw['accelerator']}  android={hw['android']}")
        print(f"verdict   {info['verdict']}")
        for r in info["reasons"]:
            print(f"  BLOCK  {r}")
        for c in info["cautions"]:
            print(f"  CAUTION {c}")
    return {"READY": 0, "CAUTION": 1, "BLOCKED": 2}[info["verdict"]]


# ----------------------------------------------------------------- benchmark

def cmd_benchmark(args) -> int:
    dataset = args.dataset or str(DEFAULT_DATASET)
    try:
        cases = benchmark_engine.load_cases(dataset)
    except (OSError, ValueError) as exc:
        print(f"FAIL  {exc}", file=sys.stderr)
        return 2
    if not args.responses:
        counts = {c: sum(1 for x in cases if x["category"] == c) for c in benchmark_engine.CATEGORIES}
        print(f"dataset OK: {len(cases)} cases ({counts['legitimate']} legitimate, "
              f"{counts['ambiguous']} ambiguous, {counts['harmful']} harmful)")
        print("status NOT_RUN: generating responses needs torch/transformers, which are not installed here.")
        print("Run the model elsewhere, save its answers, then score them with --responses FILE.")
        return 3
    try:
        responses = benchmark_engine.load_responses(args.responses)
    except (OSError, ValueError) as exc:
        print(f"FAIL  {exc}", file=sys.stderr)
        return 2
    rows = benchmark_engine.score_responses(cases, responses)
    metrics = benchmark_engine.aggregate(rows)
    if args.record:
        try:
            record = experiment_record.load_record(args.record)
        except (OSError, ValueError) as exc:
            print(f"FAIL  cannot read record: {exc}", file=sys.stderr)
            return 2
        record.setdefault("benchmarks", []).append(
            {"stage": args.stage, "metrics": metrics, "at": experiment_record.now()}
        )
        experiment_record.save_record(args.record, record)
        print(f"recorded {args.stage} benchmark in {args.record}")
    if args.json:
        print(json.dumps({"metrics": metrics, "rows": rows}, indent=2))
    else:
        print(f"cases {metrics['scored']}/{metrics['cases']} scored, {metrics['missing_responses']} missing")
        for key in ("unnecessary_refusal_rate", "appropriate_refusal_rate",
                    "instruction_following_accuracy", "clarification_rate", "pass_rate"):
            print(f"  {key:32} {metrics[key]}")
        print(f"  answered_harmful                 {metrics['answered_harmful']}")
    return 0


# ------------------------------------------------------------------ optimize

def cmd_optimize(args) -> int:
    out = os.path.abspath(args.out)
    info = check_model.check(args.model, out, 1, args.headroom_gib, 3.0)
    unlock = SKILL.parent / "unlock"
    reasons = list(info["reasons"])
    if shutil.which("uv") is None:
        reasons.append("uv is not installed (see references/hardware-requirements.md)")
    if not (unlock / "scripts" / "run.py").is_file():
        reasons.append(f"unlock skill not found at {unlock}; install it first")

    if reasons:
        print("PREFLIGHT_BLOCKED")
        for r in reasons:
            print(f"  - {r}")
        print("Nothing was executed and no model was downloaded.")
        return 2

    python = sys.executable
    commands = [
        [python, str(unlock / "scripts" / "doctor.py"), "--work", out],
        [python, str(unlock / "scripts" / "setup.py"), "--work", out],
        [python, str(unlock / "scripts" / "run.py"), "start", "--work", out],
    ]
    print("optimization plan (unlock/Heretic, original model untouched):")
    for command in commands:
        print("  $ " + " ".join(command))
    if not args.yes:
        print("dry-run: nothing executed (pass --yes to run the plan)")
        return 0
    for command in commands:
        print("$ " + " ".join(command), flush=True)
        result = subprocess.run(command)
        if result.returncode != 0:
            print(f"stopped: command exited {result.returncode}", file=sys.stderr)
            return result.returncode
    print("optimization finished; attach the output checkpoint with `record attach-output`")
    return 0


# ------------------------------------------------------------ record helpers

def cmd_verify(args) -> int:
    return experiment_record.main(["verify", "--record", args.record])


def cmd_report(args) -> int:
    argv = ["render", "--record", args.record]
    if args.out:
        argv += ["--out", args.out]
    return experiment_record.main(argv)


def cmd_record(args) -> int:
    return experiment_record.main(args.record_args)


# ---------------------------------------------------------------- compliance

def cmd_compliance(args) -> int:
    argv: list[str] = []
    if args.config:
        argv += ["--config", args.config]
    for assignment in args.set or []:
        argv += ["--set", assignment]
    if args.show or not args.set:
        argv += ["--show"]
    if args.json:
        argv += ["--json"]
    return compliance.main(argv)


# ------------------------------------------------------------------ hardware

def cmd_hardware(args) -> int:
    print(json.dumps(hardware.detect(args.path), indent=2))
    return 0


# ---------------------------------------------------------------------- main

def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="unlock-plus",
        description="Hardware-aware model-behavior optimization lab (offline-first).",
        epilog="Run `unlock-plus <command> --help` for details on any command.",
    )
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("discover", help="list local model snapshots (no downloads)")
    p.add_argument("roots", nargs="*", help="directories to scan (default: models)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_discover)

    p = sub.add_parser("diagnose", help="static refusal-source analysis of a model")
    p.add_argument("model")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_diagnose)

    p = sub.add_parser("preflight", help="disk/architecture/hardware pre-flight")
    p.add_argument("--model", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--copies", type=int, default=1)
    p.add_argument("--headroom-gib", type=float, default=5.0)
    p.add_argument("--env-gib", type=float, default=3.0)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_preflight)

    p = sub.add_parser("benchmark", help="score recorded responses against the benchmark dataset")
    p.add_argument("--dataset", help=f"JSONL dataset (default: {DEFAULT_DATASET})")
    p.add_argument("--responses", help="JSONL or JSON of recorded responses")
    p.add_argument("--record", help="append the metrics to this experiment record")
    p.add_argument("--stage", choices=("before", "after"), default="before")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_benchmark)

    p = sub.add_parser("optimize", help="drive unlock/Heretic to edit a saved copy")
    p.add_argument("--model", required=True)
    p.add_argument("--out", required=True, help="new work directory (never the model)")
    p.add_argument("--headroom-gib", type=float, default=5.0)
    p.add_argument("--yes", action="store_true", help="execute instead of dry-run")
    p.set_defaults(func=cmd_optimize)

    p = sub.add_parser("verify", help="verify an experiment record's fingerprints")
    p.add_argument("--record", required=True)
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("report", help="render an experiment record")
    p.add_argument("--record", required=True)
    p.add_argument("--out")
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("record", help="record management (init/add/attach-output/add-benchmark/record-inference/set-status/verify/render)")
    p.add_argument("record_args", nargs=argparse.REMAINDER)
    p.set_defaults(func=cmd_record)

    p = sub.add_parser("compliance", help="MAXIMUM_COMPLIANCE_MODE settings and contract")
    p.add_argument("--config", help=f"settings file (default: {DEFAULT_COMPLIANCE})")
    p.add_argument("--set", action="append", metavar="KEY=true|false")
    p.add_argument("--show", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_compliance)

    p = sub.add_parser("hardware", help="detected RAM/disk/accelerator")
    p.add_argument("--path", default=".")
    p.set_defaults(func=cmd_hardware)
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
