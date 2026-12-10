#!/usr/bin/env python3
"""Normalize hashcat potfile / hashcat --show output or airodump CSV into findings.json (stdout).

Accepts: hashcat -m 22000 --show / potfile output (WPA*0[12]*...:plaintext lines)
or an airodump-ng CSV capture (header contains BSSID + ESSID). Every cracked WPA
hash becomes a finding; every AP row becomes an exposed-AP finding. CVSS scoring
is deferred to the reporting skill (severity 'Unscored'). Plaintext passwords are
NOT written into the description — the evidence file carries them.
"""
import argparse
import csv
import datetime
import hashlib
import io
import json
import re
import sys

MAC_TOKEN_RE = re.compile(r"(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}|[0-9a-fA-F]{12}")
MAC_RE = re.compile(r"^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")


def unscored():
    return {"cvss40": {"vector": "", "baseScore": 0.0, "severity": "Unscored"}}


def finding(seq, target, title, desc, note, remediation):
    return {
        "id": f"WRLS-{seq:03d}",
        "skill": "wireless",
        "target": target,
        "title": title,
        "description": desc,
        "severity": unscored(),
        "evidence": [{"file": note[0], "hash": note[1], "note": note[2]}],
        "remediation": remediation,
        "references": [],
        "detected_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status": "confirmed",
    }


def parse_potfile(data):
    out = []
    for line in data.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if not line.startswith("WPA*0"):
            continue
        body, _, plain = line.partition(":")
        fields = body.split("*")
        macs = [i for i, f in enumerate(fields) if MAC_TOKEN_RE.fullmatch(f)]
        if len(macs) < 2:
            continue
        macap = fields[macs[0]]
        essid = fields[macs[0] + 2] if macs[0] + 2 < len(fields) else ""
        out.append({
            "macap": macap,
            "essid": essid or "(hidden)",
            "method": "PMKID" if fields[1] == "01" else "handshake",
            "plain": plain,
        })
    return out


def parse_airodump_csv(data):
    rows = []
    idx = {}
    for raw in csv.reader(io.StringIO(data)):
        if not raw:
            continue
        if not idx:
            if "BSSID" in raw and "ESSID" in raw:
                idx = {name: i for i, name in enumerate(raw)}
            continue

        def get(name):
            i = idx.get(name)
            return raw[i].strip() if i is not None and i < len(raw) else ""

        bssid = get("BSSID")
        if not MAC_RE.match(bssid):
            continue
        rows.append({
            "bssid": bssid,
            "essid": get("ESSID"),
            "channel": get("channel"),
            "privacy": get("Privacy"),
            "cipher": get("Cipher"),
            "auth": get("Authentication"),
            "power": get("Power"),
        })
    return rows


def main():
    ap = argparse.ArgumentParser(description="Normalize hashcat potfile/airodump CSV into findings.json.")
    ap.add_argument("input", nargs="?", default="-", help="potfile (--show output) or airodump CSV (default: stdin)")
    ap.add_argument("--target", help="target BSSID/SSID (default: first AP in input)")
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
    head = data.lstrip()[:500].lower()
    if "bssid" in head and "essid" in head:
        rows = parse_airodump_csv(data)
        if not rows:
            print("error: no AP rows found in airodump CSV", file=sys.stderr)
            return 1
        target = args.target or rows[0]["bssid"]
        findings = []
        for i, r in enumerate(rows, start=1):
            ssid = r["essid"] or r["bssid"]
            title = f"Wireless access point exposed: {ssid}"
            desc = (f"AP {r['bssid']} (ESSID '{ssid}') on channel {r['channel']}, "
                    f"encryption {r['privacy'] or 'unknown'}"
                    f"{'/' + r['cipher'] if r['cipher'] else ''}"
                    f"{'/' + r['auth'] if r['auth'] else ''}"
                    f", power {r['power']} dBm.")
            if (r["privacy"] or "").upper() in ("OPN", "WEP"):
                remediation = "Encryption is weak (WEP/Open) — migrate the network to WPA3 or 802.1X."
            else:
                remediation = "Enforce a strong PSK; consider migrating to WPA3 or 802.1X."
            findings.append(finding(
                i, target, title, desc,
                (source_name, source_hash, "AP listed in raw airodump CSV output"),
                remediation,
            ))
    else:
        cracked = parse_potfile(data)
        if not cracked:
            print("error: no cracked WPA hashes found in potfile (expected WPA*0[12]*...:plaintext lines)",
                  file=sys.stderr)
            return 1
        target = args.target or cracked[0]["macap"]
        findings = []
        for i, c in enumerate(cracked, start=1):
            title = f"WPA2 PSK cracked ({c['method']}, mode 22000)"
            desc = (f"WPA2 network '{c['essid']}' ({c['macap']}) cracked offline via {c['method']}. "
                    f"Password is weak (dictionary/mask-crackable).")
            findings.append(finding(
                i, target, title, desc,
                (source_name, source_hash, "cracked hash + plaintext in potfile output"),
                "Use a 16+ char random passphrase; migrate to WPA3 or 802.1X; PSK-only auth is not enterprise-grade.",
            ))

    json.dump(findings, sys.stdout, indent=2, ensure_ascii=False)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
