#!/usr/bin/env python3
"""Normalize subfinder/crt.sh passive OSINT output into findings.json (stdout).

Accepts: subfinder -json JSONL output ({"host": ..., "source": [...]}), raw
crt.sh JSON (array of {"name_value": ...}), or a plain subdomain list (one per
line, subfinder -silent / parsed crt.sh). Every unique subdomain becomes an
asset finding; wildcards are stripped, sources are merged. CVSS scoring is
deferred to the reporting skill (severity 'Unscored').
"""
import argparse
import datetime
import hashlib
import json
import re
import sys

HOST_RE = re.compile(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$")


def unscored():
    return {"cvss40": {"vector": "", "baseScore": 0.0, "severity": "Unscored"}}


def finding(seq, host, sources, note):
    return {
        "id": f"OSINT-{seq:03d}",
        "skill": "osint",
        "target": host,
        "title": f"Subdomain discovered: {host}",
        "description": f"Passive OSINT asset discovery (sources: {', '.join(sorted(sources))}). Active verification belongs to recon.",
        "severity": unscored(),
        "evidence": [{"file": note[0], "hash": note[1], "note": note[2]}],
        "remediation": "Not a vulnerability — asset inventory. Verify exposure with recon; remove orphaned subdomains from DNS.",
        "references": [],
        "detected_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status": "confirmed",
    }


def norm_name(name):
    name = name.strip().lower().lstrip("*.")
    if HOST_RE.match(name):
        return name
    return None


def parse_crtsh_json(data):
    out = []
    try:
        doc = json.loads(data)
    except json.JSONDecodeError:
        return out
    for entry in doc if isinstance(doc, list) else [doc]:
        if not isinstance(entry, dict):
            continue
        names = entry.get("name_value", "")
        for n in str(names).split("\n"):
            h = norm_name(n)
            if h:
                out.append((h, "crt.sh"))
    return out


def main():
    ap = argparse.ArgumentParser(description="Normalize subfinder/crt.sh output into findings.json.")
    ap.add_argument("input", nargs="?", default="-", help="subfinder JSONL, crt.sh JSON, or plain subdomain list (default: stdin)")
    ap.add_argument("--target", help="root domain (informational; findings are keyed per subdomain)")
    args = ap.parse_args()

    try:
        if args.input == "-":
            data = sys.stdin.read()
            source_name = "stdin"
        else:
            data = open(args.input, encoding="utf-8", errors="replace").read()
            source_name = args.input
    except OSError as e:
        print(f"error: cannot read {args.input}: {e}", file=sys.stderr)
        return 1

    source_hash = hashlib.sha256(data.encode("utf-8")).hexdigest()
    hosts = {}

    if data.lstrip().startswith("["):
        for h, src in parse_crtsh_json(data):
            hosts.setdefault(h, set()).add(src)
    else:
        for line in data.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                h = norm_name(line)
                if h:
                    hosts.setdefault(h, set()).add("passive OSINT list")
                continue
            if isinstance(d, dict) and "host" in d:
                h = norm_name(d["host"])
                if h:
                    sources = d.get("source") or ["subfinder"]
                    hosts.setdefault(h, set()).update(
                        s for s in sources if isinstance(s, str))
            elif isinstance(d, dict) and "name_value" in d:
                for n in str(d["name_value"]).split("\n"):
                    h = norm_name(n)
                    if h:
                        hosts.setdefault(h, set()).add("crt.sh")

    if not hosts:
        print("error: no valid subdomains found in input", file=sys.stderr)
        return 1

    findings = [
        finding(i, host, sources, (source_name, source_hash, "subdomain listed in passive OSINT output"))
        for i, (host, sources) in enumerate(sorted(hosts.items()), start=1)
    ]
    json.dump(findings, sys.stdout, indent=2, ensure_ascii=False)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
