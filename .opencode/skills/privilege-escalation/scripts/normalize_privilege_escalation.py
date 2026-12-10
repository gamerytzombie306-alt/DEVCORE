#!/usr/bin/env python3
"""Normalize linpeas.sh output into findings.json (stdout).

Accepts: raw linpeas.sh output (ANSI colors tolerated). Extracts unix
privilege-escalation indicators: kernel CVE candidates, SUID binaries,
capabilities (cap_...), sudo NOPASSWD entries, and writable files. Every
indicator is a CANDIDATE — manual verification per skill methodology.
CVSS scoring is deferred to the reporting skill (severity 'Unscored').
"""
import argparse
import datetime
import hashlib
import json
import re
import sys

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
HEADER_RE = re.compile(r"╣\s*(.*)")
CVE_RE = re.compile(r"\[(CVE-\d{4}-\d{4,7})\]\s*([^\]]{0,60})")
CAP_RE = re.compile(r"^(\/\S+)\s*=\s*(cap_[a-z0-9_,+]+)")
NOPASSWD_RE = re.compile(r"NOPASSWD:\s*(\S.*)$")
PATH_RE = re.compile(r"(\/[^\s]+)")


def unscored():
    return {"cvss40": {"vector": "", "baseScore": 0.0, "severity": "Unscored"}}


def finding(seq, target, title, desc, note, remediation, refs=None):
    return {
        "id": f"PRIV-{seq:03d}",
        "skill": "privilege-escalation",
        "target": target,
        "title": title,
        "description": desc,
        "severity": unscored(),
        "evidence": [{"file": note[0], "hash": note[1], "note": note[2]}],
        "remediation": remediation,
        "references": list(refs or []),
        "detected_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status": "confirmed",
    }


def parse_linpeas(data):
    findings = []
    section = ""
    in_suid = False
    in_writable = False
    for raw in data.splitlines():
        line = ANSI_RE.sub("", raw).rstrip()
        if not line.strip():
            continue
        m = HEADER_RE.search(line)
        if m:
            section = m.group(1).strip().lower()
            in_suid = "suid" in section
            in_writable = "writable" in section
            continue

        c = CVE_RE.search(line)
        if c:
            name = (c.group(2).strip() or c.group(1))
            findings.append(("kernel", c.group(1), f"{name} ({c.group(1)})", line.strip()))
            continue

        cap = CAP_RE.match(line)
        if cap:
            findings.append(("cap", f"{cap.group(2)} on {cap.group(1)}",
                             f"{cap.group(1)} = {cap.group(2)}", line.strip()))
            continue

        nop = NOPASSWD_RE.search(line)
        if nop:
            cmd = nop.group(1).strip()
            findings.append(("sudo", cmd, f"Sudo NOPASSWD: {cmd}", line.strip()))
            continue

        if in_suid and ("rws" in line or "s--" in line or line.startswith("/")):
            if "://" in line or line.startswith(("╚", "╔", "║", "═", "─")):
                continue
            for p in PATH_RE.findall(line):
                findings.append(("suid", p, f"SUID binary: {p}", line.strip()))
            continue

        if in_writable and line.startswith("/"):
            if "://" in line:
                continue
            for p in PATH_RE.findall(line):
                findings.append(("writable", p, f"Writable file: {p}", line.strip()))
    return findings


def main():
    ap = argparse.ArgumentParser(description="Normalize linpeas output into findings.json.")
    ap.add_argument("input", nargs="?", default="-", help="linpeas output file (default: stdin)")
    ap.add_argument("--target", help="target host (default: 'target')")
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
    target = args.target or "target"
    parsed = parse_linpeas(data)
    if not parsed:
        print("error: no privilege-escalation indicators found in linpeas output", file=sys.stderr)
        return 1

    seen = set()
    findings = []
    for kind, key, title, raw in parsed:
        if key in seen:
            continue
        seen.add(key)
        if kind == "kernel":
            remediation = ("Patch the kernel; kernel exploits are last-resort only, run with lab/client approval.")
            refs = [m.group(1) for m in CVE_RE.finditer(raw)]
        elif kind == "cap":
            remediation = "Remove the privileged capability from the binary (e.g. cap_setuid)."
            refs = []
        elif kind == "suid":
            remediation = "Remove the SUID bit if not required; verify GTFOBins escape paths."
            refs = []
        elif kind == "sudo":
            remediation = "Remove the NOPASSWD entry and drop the binary from sudoers; apply least privilege."
            refs = []
        else:
            remediation = "Restrict write permissions on the file/directory."
            refs = []
        findings.append(finding(
            len(findings) + 1, target, title,
            f"linpeas indicator: {raw}.",
            (source_name, source_hash, "privesc indicator in linpeas output"),
            remediation, refs,
        ))

    json.dump(findings, sys.stdout, indent=2, ensure_ascii=False)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
