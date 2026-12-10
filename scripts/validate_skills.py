#!/usr/bin/env python3
"""Validate DEVCORE skills.

Zero dependencies. Parses YAML frontmatter with a small, strict reader that
handles the subset skills actually use (scalars and nested string maps).

Checks
  1. Every skill directory contains SKILL.md.
  2. Frontmatter exists, is delimited, and parses.
  3. `name` and `description` are present and non-empty.
  4. Directory name is lowercase kebab-case, 1-64 chars, unique.
  5. Description is 40-1024 chars and contains a trigger cue.
  6. Original skills contain the required sections.
  7. No placeholder text (TODO, TBD, Lorem ipsum) in original skills.
  8. SKILL.md is not absurdly large (< 800 lines).
  9. Imported skills have UPSTREAM.md and match recorded checksums.

Exit code 0 = all checks passed, 1 = failures.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(ROOT, ".opencode", "skills")

ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PLACEHOLDERS = ("TODO", "TBD", "Lorem ipsum", "FIXME", "XXX")
REQUIRED_SECTIONS = (
    "when to use",
    "workflow",
    "expected outputs",
    "quality checklist",
    "common failure modes",
    "verification",
    "references",
)


def parse_frontmatter(text: str):
    """Return (dict, body) or (None, text) when absent/invalid."""
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    raw = text[3:end].strip("\n")
    body = text[end + 4 :]
    data = {}
    key = None
    for line in raw.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith((" ", "\t")):
            if key:
                data[key] = (data.get(key) or "") + " " + line.strip()
            continue
        if ":" not in line:
            return None, text
        k, v = line.split(":", 1)
        key = k.strip()
        data[key] = v.strip()
    return data, body


def unquote(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def check_dir(path: str):
    errors, warnings = [], []
    skill_md = os.path.join(path, "SKILL.md")
    skill_id = os.path.basename(path)
    imported = os.path.exists(os.path.join(path, "UPSTREAM.md"))

    if not os.path.isfile(skill_md):
        return [f"{skill_id}: missing SKILL.md"], []
    if not ID_RE.match(skill_id) or len(skill_id) > 64:
        errors.append(f"{skill_id}: directory name is not lowercase kebab-case")

    text = open(skill_md, encoding="utf-8").read()
    fm, body = parse_frontmatter(text)
    if fm is None:
        return [f"{skill_id}: missing or invalid YAML frontmatter"], []

    name = unquote(fm.get("name", ""))
    desc = unquote(fm.get("description", ""))
    if not name:
        errors.append(f"{skill_id}: frontmatter name is empty")
    if not desc:
        errors.append(f"{skill_id}: frontmatter description is empty")
    elif not imported and not (40 <= len(desc) <= 1024):
        errors.append(f"{skill_id}: description length {len(desc)} outside 40-1024")
    if desc and not imported:
        lower = desc.lower()
        if not any(k in lower for k in ("use when", "use for", "use before", "use ")):
            warnings.append(f"{skill_id}: description has no explicit trigger phrase")

    lines = text.count("\n") + 1
    if lines > 800:
        errors.append(f"{skill_id}: SKILL.md has {lines} lines (> 800)")

    lower_body = body.lower()
    if imported:
        # Upstream skills have their own section conventions; only sanity-check.
        pass
    else:
        for section in REQUIRED_SECTIONS:
            if f"## {section}" not in lower_body and f"# {section}" not in lower_body:
                # allow "### Foo" headings containing the keyword
                if section not in lower_body:
                    errors.append(f"{skill_id}: missing section '{section}'")
        for ph in PLACEHOLDERS:
            if ph in body:
                errors.append(f"{skill_id}: placeholder text found: {ph}")

    # Code-span paths to shared references must resolve (they are often not
    # markdown links, so the link checker cannot see them). Imported skills are
    # pristine upstream content and may reference sibling upstream skills; their
    # paths are reported by check_links.py instead, never patched.
    if not imported:
        for rel in re.findall(r"`((?:\.\./)*references/\S+?\.(?:md|py|sh))`", body):
            target = os.path.normpath(os.path.join(path, rel))
            if not os.path.exists(target):
                errors.append(f"{skill_id}: referenced path does not exist: {rel}")

    # Imports must have a valid provenance file and intact checksums.
    if imported:
        up = open(os.path.join(path, "UPSTREAM.md"), encoding="utf-8").read()
        for field in ("Upstream:", "commit:", "Licence:", "Imported:"):
            if field not in up:
                errors.append(f"{skill_id}: UPSTREAM.md missing '{field}'")
        for digest, rel in re.findall(r"^([0-9a-f]{64})  (.+)$", up, re.M):
            fp = os.path.join(path, rel)
            if not os.path.isfile(fp):
                errors.append(f"{skill_id}: provenance file missing: {rel}")
                continue
            got = hashlib.sha256(open(fp, "rb").read()).hexdigest()
            if got != digest:
                errors.append(f"{skill_id}: checksum mismatch: {rel}")
    return errors, warnings


def main() -> int:
    if not os.path.isdir(SKILLS_DIR):
        print(f"FAIL: skills directory not found: {SKILLS_DIR}")
        return 1

    dirs = sorted(
        d for d in os.listdir(SKILLS_DIR) if os.path.isdir(os.path.join(SKILLS_DIR, d))
    )
    if not dirs:
        print("FAIL: no skills found")
        return 1

    errors, warnings = [], []
    seen = {}
    for d in dirs:
        e, w = check_dir(os.path.join(SKILLS_DIR, d))
        errors += e
        warnings += w
        key = d.lower()
        if key in seen:
            errors.append(f"duplicate id: {d} and {seen[key]}")
        seen[key] = d

    total = len(dirs)
    imported = sum(
        1 for d in dirs if os.path.exists(os.path.join(SKILLS_DIR, d, "UPSTREAM.md"))
    )

    print(f"skills: {total} (original: {total - imported}, imported: {imported})")
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"FAIL  {e}")

    if errors:
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"\nOK: {total} skills validated, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
