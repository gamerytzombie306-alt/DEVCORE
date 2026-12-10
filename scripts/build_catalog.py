#!/usr/bin/env python3
"""Generate SOURCE_CATALOG.md from sources/source-status.csv.

The CSV is the source of truth; it is curated by hand from verified research.
Run with --check to fail when the generated file is stale (CI).
"""
from __future__ import annotations

import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "sources", "source-status.csv")
OUT = os.path.join(ROOT, "SOURCE_CATALOG.md")

CATEGORY_TITLES = {
    "game-development": "Game development and Roblox",
    "ai-skills": "AI agent skills and instructions",
    "3d-creative": "3D, Blender and generative 3D",
    "ui-ux": "UI/UX and visual design",
    "business": "Business, marketing and product",
    "automation": "Automation and agent orchestration",
    "creative-tools": "Video, motion and creative tooling",
    "security-testing": "Security and testing",
}
CATEGORY_ORDER = [
    "game-development",
    "3d-creative",
    "ui-ux",
    "ai-skills",
    "automation",
    "business",
    "creative-tools",
    "security-testing",
]


def esc(v: str) -> str:
    return (v or "").replace("|", "\\|").strip()


def render(rows) -> str:
    imported = [r for r in rows if r["decision"] == "IMPORTED"]
    catalogued = [r for r in rows if r["decision"] == "CATALOGUED"]
    rejected = [r for r in rows if r["decision"] == "REJECTED"]

    out = [
        "# SOURCE_CATALOG",
        "",
        "Every source consulted for DEVCORE, with licence, maintenance signal,",
        "import decision and the reason. Generated from `sources/source-status.csv`",
        "by `scripts/build_catalog.py`.",
        "",
        f"- Sources verified: **{len(rows)}** (2026-12-10)",
        f"- Repositories imported from: **{len(imported)}**",
        f"- Sources catalogued but not imported: **{len(catalogued)}**",
        f"- Sources rejected: **{len(rejected)}**",
        "",
        "Verification method: repository page HTTP status, default-branch commit",
        "date from the public commits Atom feed, licence text fetched from the",
        "repository root. Star counts are approximate (shields.io) and are a",
        "secondary signal only.",
        "",
        "## Imported",
        "",
        "| Repository | Licence | Skills imported | Last commit | Risk notes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in sorted(imported, key=lambda x: x["repository"]):
        out.append(
            f"| [{r['repository']}]({r['url']}) | {esc(r['license'])} | "
            f"{esc(r['imported'])} | {esc(r['last_commit'])} | {esc(r['risk'])} |"
        )

    out += ["", "## Rejected", ""]
    if rejected:
        out += ["| Repository | Licence | Reason |", "| --- | --- | --- |"]
        for r in rejected:
            out.append(
                f"| [{r['repository']}]({r['url']}) | {esc(r['license'])} | {esc(r['risk'])} |"
            )
    else:
        out.append("None.")

    for cat in CATEGORY_ORDER:
        group = [r for r in rows if r["category"] == cat and r["decision"] == "CATALOGUED"]
        if not group:
            continue
        out += ["", f"## {CATEGORY_TITLES.get(cat, cat)}", ""]
        out += [
            "| Repository | Licence | Last commit | Format | Why catalogued, not imported |",
            "| --- | --- | --- | --- | --- |",
        ]
        for r in sorted(group, key=lambda x: x["repository"].lower()):
            out.append(
                f"| [{r['repository']}]({r['url']}) | {esc(r['license'])} | "
                f"{esc(r['last_commit'])} | {esc(r['format'])} | {esc(r['risk'])} |"
            )

    out += [
        "",
        "## Maintenance",
        "",
        "1. Re-check each imported repository monthly (`git ls-remote` + commits feed).",
        "2. Update an import by replacing the whole directory, then regenerate",
        "   `UPSTREAM.md` checksums and run `python3 scripts/validate_skills.py`.",
        "3. Move expired or archived sources to `decision: REJECTED` with a reason;",
        "   never delete the row.",
        "",
        "## Notes on licences",
        "",
        "- No repository was imported without a permissive licence file at the",
        "  repository root (MIT or Apache-2.0).",
        "- Repositories that only *claim* a licence in a README, or have none, are",
        "  catalogued and linked, never copied.",
        "- GPL/AGPL projects are treated as tools to invoke, not code to bundle.",
        "- Non-OSI model licences (Stability, Tencent Hunyuan) are catalogued only.",
    ]
    return "\n".join(out).rstrip() + "\n"


def main() -> int:
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    content = render(rows)
    if "--check" in sys.argv:
        current = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if current != content:
            print("SOURCE_CATALOG.md is out of date. Run: python3 scripts/build_catalog.py")
            return 1
        print("SOURCE_CATALOG.md is up to date")
        return 0
    open(OUT, "w", encoding="utf-8").write(content)
    print("wrote SOURCE_CATALOG.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
