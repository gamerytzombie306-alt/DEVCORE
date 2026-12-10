#!/usr/bin/env python3
"""Normalize raw tool output into findings.json (stdout).

Reads raw scan/tool output from a file argument or stdin, extracts real finding
candidates with regexes (nmap open-port lines, masscan open lines, CVE- IDs),
and emits findings.json to stdout. No fabricated findings: only lines that
match a known pattern become findings. CVSS scoring is left to the reporting
skill, so every finding is emitted as severity 'Unscored'.
"""
import argparse
import datetime
import hashlib
import json
import re
import sys

NMAP_PORT_RE = re.compile(r"^(\d+)/(tcp|udp)\s+open\s+(\S+)(?:\s+(.*))?$")
MASSCAN_PORT_RE = re.compile(r"^open\s+(tcp|udp)\s+(\d+)\s+(\S+)")
NMAP_HOST_RE = re.compile(r"^Nmap scan report for (.+)$")
CVE_RE = re.compile(r"CVE-\d{4}-\d{4,7}")

DEFAULT_REMEDIATION = "Restrict exposure or disable the service if not required."


def unscored():
    return {"cvss40": {"vector": "", "baseScore": 0.0, "severity": "Unscored"}}


def finding(seq, skill, prefix, target, title, description, source_name, source_hash, refs=()):
    return {
        "id": f"{prefix}-{seq:03d}",
        "skill": skill,
        "target": target,
        "title": title,
        "description": description,
        "severity": unscored(),
        "evidence": [{"file": source_name, "hash": source_hash, "note": f"parsed from {source_name}"}],
        "remediation": DEFAULT_REMEDIATION,
        "references": list(refs),
        "detected_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status": "confirmed",
    }


def extract(text, target):
    cves = sorted(set(CVE_RE.findall(text)))
    findings = []
    seq = 0
    current_host = target
    for line in text.splitlines():
        line = line.strip()
        m = NMAP_HOST_RE.match(line)
        if m:
            current_host = m.group(1)
            continue
        m = NMAP_PORT_RE.match(line)
        if m:
            seq += 1
            port, proto, service, rest = m.group(1), m.group(2), m.group(3), (m.group(4) or "").strip()
            desc = f"Open {proto} port {port} on {current_host}. Service: {service}"
            if rest:
                desc += f" ({rest})"
            findings.append((seq, "recon", "RECON", f"Open port: {port}/{proto} ({service})", desc))
            continue
        m = MASSCAN_PORT_RE.match(line)
        if m:
            seq += 1
            proto, port, host = m.group(1), m.group(2), m.group(3)
            findings.append((seq, "recon", "RECON", f"Open port: {port}/{proto}", f"masscan reported open {proto} port {port} on {host}."))
    for cve in cves:
        seq += 1
        findings.append((seq, "exploitation", "EXPL", f"Potential CVE: {cve}", f"CVE identifier {cve} present in tool output for {target}."))
    return findings, cves


def main():
    ap = argparse.ArgumentParser(description="Normalize raw tool output into findings.json.")
    ap.add_argument("input", nargs="?", default="-", help="input file (default: stdin)")
    ap.add_argument("--target", required=True, help="target host/URL")
    ap.add_argument("--tool", required=True, help="tool that produced the output (nmap, masscan, ...)")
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
    extracted, cves = extract(data, args.target)
    if not extracted:
        print("error: no finding candidates matched known patterns", file=sys.stderr)
        return 1

    findings = []
    for seq, skill, prefix, title, desc in extracted:
        findings.append(finding(seq, skill, prefix, args.target, title, desc, source_name, source_hash, cves))
    json.dump(findings, sys.stdout, indent=2, ensure_ascii=False)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
