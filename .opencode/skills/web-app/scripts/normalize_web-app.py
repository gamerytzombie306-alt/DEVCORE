#!/usr/bin/env python3
"""Normalize nuclei JSONL or ffuf JSON output into findings.json (stdout).

Accepts: nuclei -jsonl output (one JSON object per line) or ffuf -o JSON
output (JSON array/object with 'results'). Every template match (nuclei)
or discovered path (ffuf) becomes a finding; CVE/CWE IDs become references.
CVSS scoring is deferred to the reporting skill (severity 'Unscored').
"""
import argparse
import datetime
import hashlib
import json
import re
import sys
from urllib.parse import urlparse

CVE_RE = re.compile(r"CVE-\d{4}-\d{4,7}")
CWE_RE = re.compile(r"CWE-\d+")


def unscored():
    return {"cvss40": {"vector": "", "baseScore": 0.0, "severity": "Unscored"}}


def finding(seq, target, title, desc, note, refs, remediation):
    return {
        "id": f"WEB-{seq:03d}",
        "skill": "web-app",
        "target": target,
        "title": title,
        "description": desc,
        "severity": unscored(),
        "evidence": [{"file": note[0], "hash": note[1], "note": note[2]}],
        "remediation": remediation,
        "references": list(refs),
        "detected_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status": "confirmed",
    }


def parse_nuclei_jsonl(data):
    matches = []
    for line in data.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(d, dict) or "template-id" not in d:
            continue
        info = d.get("info", {}) or {}
        refs = [r for r in info.get("reference", []) or [] if isinstance(r, str)]
        cls = info.get("classification", {}) or {}
        refs += cls.get("cve-id", []) or []
        cwes = cls.get("cwe-id", []) or []
        matches.append({
            "template": d.get("template-id", ""),
            "name": info.get("name") or d.get("template-id", "template match"),
            "severity": info.get("severity", "unknown"),
            "matched": d.get("matched-at") or d.get("host") or "unknown",
            "refs": sorted(set(refs)),
            "cwes": sorted(set(cwes)),
        })
    return matches


def parse_ffuf_json(data):
    doc = json.loads(data)
    results = doc.get("results", []) if isinstance(doc, dict) else doc
    if not isinstance(results, list):
        return []
    out = []
    for r in results:
        if not isinstance(r, dict):
            continue
        url = r.get("url", "")
        status = r.get("status")
        out.append({
            "url": url,
            "status": status,
            "length": r.get("length"),
            "words": r.get("words"),
        })
    return out


def main():
    ap = argparse.ArgumentParser(description="Normalize nuclei/ffuf output into findings.json.")
    ap.add_argument("input", nargs="?", default="-", help="nuclei JSONL or ffuf JSON file (default: stdin)")
    ap.add_argument("--target", help="target host/URL (default: host from first match)")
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

    stripped = data.lstrip()
    if stripped.startswith("["):
        ffuf = parse_ffuf_json(data)
        if not ffuf:
            print("error: no results in ffuf JSON", file=sys.stderr)
            return 1
        cves = sorted(set(CVE_RE.findall(data)))
        target = args.target or (urlparse(ffuf[0]["url"]).netloc or ffuf[0]["url"])
        findings = []
        for i, r in enumerate(ffuf, start=1):
            title = f"Discovered path: {r['url']} (HTTP {r['status']})"
            desc = f"ffuf discovered {r['url']} with status {r['status']}"
            if r["length"] is not None:
                desc += f", length {r['length']}"
            findings.append(finding(
                i, target, title, desc,
                (source_name, hashlib.sha256(data.encode("utf-8")).hexdigest(),
                 "path reported in raw ffuf JSON output"),
                cves,
                "Restrict or remove the discovered path if it is not required to be public.",
            ))
    else:
        matches = parse_nuclei_jsonl(data)
        if not matches:
            print("error: no nuclei template matches found in input", file=sys.stderr)
            return 1
        target = args.target or urlparse(matches[0]["matched"]).netloc or matches[0]["matched"]
        findings = []
        for i, m in enumerate(matches, start=1):
            refs = list(m["refs"]) + list(m["cwes"])
            title = f"Template match: {m['name']}"
            desc = (f"nuclei template '{m['template']}' (severity {m['severity']}) "
                    f"matched at {m['matched']}.")
            findings.append(finding(
                i, target, title, desc,
                (source_name, hashlib.sha256(data.encode("utf-8")).hexdigest(),
                 "template match reported in raw nuclei JSONL output"),
                refs,
                "Review the matched issue against the template reference and apply the vendor fix or configuration change; verify by retest.",
            ))

    json.dump(findings, sys.stdout, indent=2, ensure_ascii=False)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
