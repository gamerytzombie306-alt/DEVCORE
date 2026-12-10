#!/usr/bin/env python3
"""Build the DEVCORE skill dependency graph.

Edges come from skill frontmatter:
  metadata.devcore/requires: [skill-a, skill-b]
  metadata.devcore.modes: [MODE_A, MODE_B]

Outputs:
  skill-graph.json  machine-readable
  SKILL_GRAPH.md    human-readable

Checks: referenced skills and modes exist, no cycles in `requires`, no self-edge.
Run with --check to fail when the generated files are stale (CI).
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(ROOT, ".opencode", "skills")
MODES_JSON = os.path.join(ROOT, "modes", "modes.json")
JSON_OUT = os.path.join(ROOT, "skill-graph.json")
MD_OUT = os.path.join(ROOT, "SKILL_GRAPH.md")


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    data, key = {}, None
    for line in text[3:end].splitlines():
        if not line.strip():
            continue
        if line.startswith((" ", "\t")):
            if key and ":" in line:
                k, v = line.strip().split(":", 1)
                data[f"{key}.{k}"] = v.strip()
            continue
        if ":" in line:
            key, value = line.split(":", 1)
            key = key.strip()
            data[key] = value.strip()
    return data


def parse_list(value: str) -> list[str]:
    value = (value or "").strip()
    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1]
    return [v.strip().strip("\"'") for v in value.split(",") if v.strip()]


def collect():
    skills = {}
    for sid in sorted(os.listdir(SKILLS_DIR)):
        p = os.path.join(SKILLS_DIR, sid, "SKILL.md")
        if not os.path.isfile(p):
            continue
        fm = parse_frontmatter(open(p, encoding="utf-8").read())
        skills[sid] = {
            "requires": parse_list(fm.get("metadata.devcore/requires", "")),
            "modes": parse_list(fm.get("metadata.devcore/modes", "")),
            "imported": os.path.exists(os.path.join(SKILLS_DIR, sid, "UPSTREAM.md")),
        }
    return skills


def validate(skills, modes):
    errors = []
    for sid, s in skills.items():
        for req in s["requires"]:
            if req not in skills:
                errors.append(f"{sid}: requires unknown skill '{req}'")
            if req == sid:
                errors.append(f"{sid}: requires itself")
        for m in s["modes"]:
            if m not in modes:
                errors.append(f"{sid}: references unknown mode '{m}'")
    # cycle detection
    state = {}

    def visit(n, stack):
        if state.get(n) == "done":
            return
        if state.get(n) == "visiting":
            cycle = " -> ".join(stack + [n])
            errors.append(f"cycle in requires: {cycle}")
            return
        state[n] = "visiting"
        for req in skills[n]["requires"]:
            if req in skills:
                visit(req, stack + [n])
        state[n] = "done"

    for sid in skills:
        visit(sid, [])
    return errors


def build(skills, modes):
    edges = []
    for sid, s in skills.items():
        for req in s["requires"]:
            edges.append({"from": sid, "to": req, "type": "requires"})
    return {"skills": skills, "modes": list(modes), "edges": edges}


def render_md(graph, skills, modes):
    lines = [
        "# SKILL_GRAPH",
        "",
        "Dependency graph generated from skill frontmatter by `scripts/build_graph.py`.",
        "Machine-readable: `skill-graph.json`.",
        "",
        f"- Skills: **{len(skills)}** (imported {sum(1 for s in skills.values() if s['imported'])})",
        f"- Explicit `requires` edges: **{len(graph['edges'])}**",
        f"- Modes: **{len(modes)}**",
        "",
        "## Requires edges",
        "",
        "| Skill | Requires |",
        "| --- | --- |",
    ]
    for sid in sorted(skills):
        reqs = skills[sid]["requires"]
        if reqs:
            lines.append(f"| `{sid}` | {', '.join('`'+r+'`' for r in reqs)} |")
    lines += ["", "## Skill counts per mode", "", "| Mode | Skills |", "| --- | --- |"]
    for m in modes:
        lines.append(f"| {m} | {len(modes[m])} |")
    lines += [
        "",
        "## Leaves and hubs",
        "",
        "Imported skills carry no DEVCORE metadata and are graph leaves. Modes are",
        "the routing layer; `requires` is the correctness layer (e.g. an offensive",
        "skill requires the authorization gate).",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    skills = collect()
    modes_data = json.load(open(MODES_JSON, encoding="utf-8"))["modes"]
    modes = {m: v["skills"] for m, v in modes_data.items()}
    errors = validate(skills, modes)
    if errors:
        for e in errors:
            print(f"FAIL  {e}")
        return 1
    graph = build(skills, modes)
    js = json.dumps(graph, indent=2, sort_keys=True) + "\n"
    md = render_md(graph, skills, modes)
    if "--check" in sys.argv:
        cur_js = open(JSON_OUT).read() if os.path.exists(JSON_OUT) else ""
        cur_md = open(MD_OUT).read() if os.path.exists(MD_OUT) else ""
        if cur_js != js or cur_md != md:
            print("graph outputs are stale. Run: python3 scripts/build_graph.py")
            return 1
        print("skill graph is up to date")
        return 0
    open(JSON_OUT, "w").write(js)
    open(MD_OUT, "w").write(md)
    print(f"wrote skill-graph.json and SKILL_GRAPH.md ({len(skills)} skills, {len(graph['edges'])} edges)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
