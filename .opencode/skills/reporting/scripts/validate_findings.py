#!/usr/bin/env python3
"""QC gate for pentest findings.

Validates a findings.json file against schemas/findings.schema.json (draft-07)
using a small stdlib-only validator, then applies reporting QC gates:
  - at least one evidence entry per finding (schema minItems)
  - sha256 evidence hashes well-formed
  - CVSS 4.0 severity band consistent with baseScore
  - "Unscored" marker: empty vector + baseScore 0.0
  - detected_at parses as ISO 8601
  - --check-files: evidence file exists on disk + real sha256 matches

Exit codes: 0 = valid, 1 = invalid, 2 = usage error.
--fix --status <status> [--id <id>] rewrites statuses in place.
--check-files verifies evidence file existence + real sha256 (path relative to findings.json dir, case/run root fallback).
"""
import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

SEVERITY_BANDS = [("Low", 0.0, 3.9), ("Medium", 4.0, 6.9), ("High", 7.0, 8.9), ("Critical", 9.0, 10.0)]
SHA256_RE = re.compile(r"^[a-fA-F0-9]{64}$")
ISO8601_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$")
STATUSES = ("open", "confirmed", "false-positive", "fixed")


def schema_path():
    here = Path(__file__).resolve()
    candidates = [here.parents[3] / "schemas" / "findings.schema.json", Path("schemas") / "findings.schema.json"]
    for c in candidates:
        if c.is_file():
            return c
    raise SystemExit("error: schemas/findings.schema.json not found")


def load_schema():
    with open(schema_path()) as f:
        return json.load(f)

def resolve_items(schema):
    """Dereference items.$ref (draft-07 $defs/definitions) so the mini-validator sees the real object schema."""
    items = schema.get("items", {})
    if isinstance(items, dict) and "$ref" in items:
        name = items["$ref"].rsplit("/", 1)[-1]
        for key in ("$defs", "definitions"):
            if name in schema.get(key, {}):
                return schema[key][name]
    return items

def resolve_evidence(base, rel):
    """Resolve an evidence path relative to the findings.json directory, walking up to the case/run root."""
    p = Path(rel)
    if p.is_absolute():
        return p if p.is_file() else None
    cur = base
    for _ in range(8):
        cand = cur / rel
        if cand.is_file():
            return cand
        if cur.parent == cur:
            break
        cur = cur.parent
    return None

def check_files(findings, findings_path):
    """QC gate: every evidence file must exist on disk and its real sha256 must match."""
    base = Path(findings_path).resolve().parent
    errors = []
    for f in findings:
        for ev in f.get("evidence", []):
            rel = ev.get("file", "")
            resolved = resolve_evidence(base, rel)
            if resolved is None:
                errors.append(f"{f['id']}: file not found: {rel}")
                continue
            actual = hashlib.sha256(resolved.read_bytes()).hexdigest()
            if actual.lower() != ev.get("hash", "").lower():
                errors.append(f"{f['id']}: hash mismatch: {rel} (expected {ev.get('hash')}, got {actual})")
    return errors


def validate(instance, schema, path="$", defs=None):
    """Minimal draft-07 validator covering the subset used by findings.schema.json."""
    errors = []
    if "type" in schema:
        types = {"string": str, "object": dict, "array": list, "number": (int, float), "boolean": bool}
        if not isinstance(instance, types[schema["type"]]):
            errors.append(f"{path}: expected {schema['type']}, got {type(instance).__name__}")
            return errors
    if schema.get("type") == "object":
        if schema.get("additionalProperties") is False:
            for key in instance:
                if key not in schema.get("properties", {}):
                    errors.append(f"{path}: additional property '{key}' not allowed")
        for key, sub in schema.get("properties", {}).items():
            if key in instance:
                errors.extend(validate(instance[key], sub, f"{path}.{key}"))
    if "required" in schema:
        for key in schema["required"]:
            if key not in instance:
                errors.append(f"{path}: missing required property '{key}'")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: value {instance!r} not in enum {schema['enum']}")
    if "pattern" in schema and not re.search(schema["pattern"], str(instance)):
        errors.append(f"{path}: value {instance!r} does not match pattern {schema['pattern']}")
    if "items" in schema and schema.get("type") == "array":
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: fewer than {schema['minItems']} items")
        items = schema["items"]
        if isinstance(items, dict) and "$ref" in items:
            name = items["$ref"].rsplit("/", 1)[-1]
            items = (defs or {}).get(name, items)
        for i, item in enumerate(instance):
            errors.extend(validate(item, items, f"{path}[{i}]", defs))
    if isinstance(instance, (int, float)):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum {schema['maximum']}")
    return errors


def qc_checks(f):
    errors = []
    sev = f.get("severity", {}).get("cvss40", {})
    score, text, vector = sev.get("baseScore"), sev.get("severity"), sev.get("vector", "")
    if text == "Unscored":
        if vector != "" or score not in (0, 0.0):
            errors.append(f"{f['id']}: 'Unscored' requires empty vector and baseScore 0.0")
    else:
        if not vector.startswith("CVSS:4.0/"):
            errors.append(f"{f['id']}: CVSS 4.0 vector must start with 'CVSS:4.0/'")
        for label, lo, hi in SEVERITY_BANDS:
            if text == label and not (lo <= score <= hi):
                errors.append(f"{f['id']}: baseScore {score} inconsistent with severity '{text}'")
    for ev in f.get("evidence", []):
        if not SHA256_RE.match(ev.get("hash", "")):
            errors.append(f"{f['id']}: evidence hash {ev.get('hash')!r} is not a valid sha256")
    if not ISO8601_RE.match(f.get("detected_at", "")):
        errors.append(f"{f['id']}: detected_at {f.get('detected_at')!r} is not ISO 8601")
    return errors


def main():
    ap = argparse.ArgumentParser(description="Validate findings.json against findings.schema.json (QC gate).")
    ap.add_argument("findings", help="path to findings.json")
    ap.add_argument("--fix", action="store_true", help="rewrite the file with --status applied")
    ap.add_argument("--status", choices=STATUSES, help="status to set (requires --fix)")
    ap.add_argument("--id", help="only touch findings with this id (requires --fix)")
    ap.add_argument("--check-files", action="store_true", help="verify every evidence file exists on disk and its sha256 matches (default: off)")
    args = ap.parse_args()
    if args.fix and not args.status:
        ap.error("--fix requires --status")
    if args.status and not args.fix:
        ap.error("--status requires --fix")

    try:
        findings = json.loads(Path(args.findings).read_text())
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: cannot read {args.findings}: {e}", file=sys.stderr)
        return 1
    if not isinstance(findings, list):
        print("error: findings.json must be a JSON array", file=sys.stderr)
        return 1

    schema = load_schema()
    items_schema = resolve_items(schema) if schema.get("type") == "array" else schema
    errors = []
    for i, f in enumerate(findings):
        errors.extend(validate(f, items_schema, f"findings[{i}]"))
        errors.extend(qc_checks(f))
    if args.check_files:
        errors.extend(check_files(findings, args.findings))

    if args.fix:
        for f in findings:
            if not args.id or f.get("id") == args.id:
                f["status"] = args.status
        Path(args.findings).write_text(json.dumps(findings, indent=2, ensure_ascii=False) + "\n")
        print(f"fixed: set status={args.status} on matching findings")

    if errors:
        print("INVALID:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"OK: {len(findings)} finding(s) valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
