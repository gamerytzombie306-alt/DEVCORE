#!/usr/bin/env python3
"""Generate SOURCE_PROVENANCE.md and LICENSE_AUDIT.md from UPSTREAM.md files.

The per-skill UPSTREAM.md is the source of truth: repository, commit, import
date, licence and checksums. This script groups them by upstream repository so
the two registry documents cannot drift from what was actually imported.

Run with --check to fail when either document is stale (CI).
"""
from __future__ import annotations

import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, ".opencode", "skills")


def parse_upstream(path: str) -> dict:
    text = open(path, encoding="utf-8").read()
    get = lambda pat: (re.search(pat, text, re.S).group(1).strip() if re.search(pat, text, re.S) else "")
    repo = get(r"\*\*Upstream:\*\*\s*https://github\.com/([^\s]+)")
    commit = get(r"\*\*Upstream commit:\*\*\s*`?([0-9a-f]{7,40})")
    imported = get(r"\*\*Imported:\*\*\s*([0-9-]+)")
    lic_raw = get(r"\*\*Licence:\*\*\s*([^\n]+)")
    lic = re.split(r"\s+[-–—]\s+|\s+\(full text|full text", lic_raw)[0].strip()
    lic_file = get(r"`(licenses/[^`]+)`")
    if not lic_file:
        lic_file = "LICENSE (in skill directory)"
    return {
        "repo": repo,
        "commit": commit,
        "imported": imported,
        "licence": lic,
        "licence_file": lic_file,
    }


def collect():
    by_repo = defaultdict(lambda: {"skills": [], "commits": set(), "licences": set(), "files": set(), "imported": set()})
    for d in sorted(os.listdir(SKILLS)):
        up = os.path.join(SKILLS, d, "UPSTREAM.md")
        if not os.path.isfile(up):
            continue
        m = parse_upstream(up)
        if not m["repo"]:
            continue
        r = by_repo[m["repo"]]
        r["skills"].append(d)
        r["commits"].add(m["commit"])
        r["licences"].add(m["licence"])
        r["files"].add(m["licence_file"])
        r["imported"].add(m["imported"])
    return by_repo


def render_provenance(by_repo) -> str:
    total = sum(len(v["skills"]) for v in by_repo.values())
    out = [
        "# SOURCE_PROVENANCE",
        "",
        "Registry of every skill imported into DEVCORE. Generated from the",
        "`UPSTREAM.md` inside each imported skill by `scripts/build_provenance.py`.",
        "",
        f"- Upstream repositories: **{len(by_repo)}**",
        f"- Imported skills: **{total}**",
        "- Method: byte-identical copy at the recorded commit, SHA-256 checksums",
        "  in `UPSTREAM.md`, verified by `scripts/validate_skills.py`.",
        "",
        "| Repository | Skills | Commit | Licence | Imported |",
        "| --- | --- | --- | --- | --- |",
    ]
    for repo in sorted(by_repo, key=str.lower):
        v = by_repo[repo]
        out.append(
            f"| [{repo}](https://github.com/{repo}) | {len(v['skills'])} | "
            f"`{', '.join(sorted(v['commits']))}` | {', '.join(sorted(v['licences']))} | "
            f"{', '.join(sorted(v['imported']))} |"
        )
    out += [
        "",
        "## Imported skill ids by repository",
        "",
    ]
    for repo in sorted(by_repo, key=str.lower):
        out += [f"### {repo}", "", ", ".join(f"`{s}`" for s in sorted(by_repo[repo]["skills"])), ""]
    out += [
        "## Rules",
        "",
        "1. Imported directories are never edited.",
        "2. An update replaces the whole directory and regenerates `UPSTREAM.md`.",
        "3. `scripts/validate_skills.py` fails on any checksum mismatch.",
        "4. Licences are stored verbatim in `licenses/`.",
        "",
    ]
    return "\n".join(out)


def render_licences(by_repo) -> str:
    out = [
        "# LICENSE_AUDIT",
        "",
        "Licence summary for DEVCORE V2. Generated from `UPSTREAM.md` files by",
        "`scripts/build_provenance.py`.",
        "",
        "## Repository licence",
        "",
        "Original DEVCORE content is **MIT** (see `LICENSE`). Imported skills keep",
        "their upstream licence and are not relicensed by inclusion.",
        "",
        "## Imported upstreams",
        "",
        "| Repository | Skills | Licence | Licence text |",
        "| --- | --- | --- | --- |",
    ]
    for repo in sorted(by_repo, key=str.lower):
        v = by_repo[repo]
        files = ", ".join(f"`{f}`" for f in sorted(v["files"]))
        out.append(f"| {repo} | {len(v['skills'])} | {', '.join(sorted(v['licences']))} | {files} |")
    out += [
        "",
        "## Compliance rules applied",
        "",
        "- Nothing was imported without a permissive licence file at the upstream",
        "  root (or a per-skill licence file).",
        "- Unlicensed repositories are catalogued and linked, never copied.",
        "- GPL/AGPL tools are invoked, not bundled (except the pre-existing",
        "  `unlock` skill, which is isolated under its own AGPL licence).",
        "- Copyleft notice: `unlock` (AGPL-3.0-or-later) and `unlock-plus`, which",
        "  builds on it, are copyleft. They live in their own directories, carry",
        "  their own licence, and are NOT covered by the repository's MIT licence.",
        "  Redistributing a combined work that includes them triggers AGPL",
        "  obligations (source availability to network users). Treat them as a",
        "  separate module if you redistribute DEVCORE commercially.",
        "- Apache-2.0 imports keep their licence text; no NOTICE file existed at",
        "  the imported paths.",
        "",
        "## Not bundled (catalogued only)",
        "",
        "GPL/AGPL/non-OSI/unlicensed projects: Blender (GPL-2.0), Rojo/StyLua/",
        "selene (AGPL-3.0), PyMeshLab (GPL-3.0), ComfyUI (GPL-3.0), FFmpeg",
        "(LGPL-2.1+), n8n (Sustainable Use), Remotion (company licence), Stability",
        "and Tencent 3D models (community licences), hardw00t/ai-security-arsenal",
        "(no licence). See `SOURCE_CATALOG.md`.",
        "",
    ]
    return "\n".join(out)


def main() -> int:
    by_repo = collect()
    outputs = {
        os.path.join(ROOT, "SOURCE_PROVENANCE.md"): render_provenance(by_repo),
        os.path.join(ROOT, "LICENSE_AUDIT.md"): render_licences(by_repo),
    }
    if "--check" in sys.argv:
        stale = [p for p, c in outputs.items() if not os.path.exists(p) or open(p).read() != c]
        if stale:
            print("stale: " + ", ".join(os.path.basename(p) for p in stale))
            print("Run: python3 scripts/build_provenance.py")
            return 1
        print("provenance and licence registries are up to date")
        return 0
    for p, c in outputs.items():
        open(p, "w").write(c)
        print(f"wrote {os.path.basename(p)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
