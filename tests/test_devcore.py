#!/usr/bin/env python3
"""DEVCORE self-tests.

Runs the repository validators and asserts their behaviour, including that the
validator actually rejects a malformed skill. No network access required.

Usage: python3 tests/test_devcore.py
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
failures: list[str] = []
passes = 0


def run(cmd, cwd=ROOT):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=180)


def check(name: str, ok: bool, detail: str = ""):
    global passes
    if ok:
        passes += 1
        print(f"PASS  {name}")
    else:
        failures.append(name)
        print(f"FAIL  {name}  {detail.strip()[:400]}")


def main() -> int:
    # 1. Syntax check of every Python file.
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in {".git", "node_modules", "__pycache__"}]
        for f in files:
            if f.endswith(".py"):
                p = os.path.join(base, f)
                r = run([PY, "-m", "py_compile", p])
                check(f"py_compile {os.path.relpath(p, ROOT)}", r.returncode == 0, r.stderr)

    # 2. Skill validation.
    r = run([PY, "scripts/validate_skills.py"])
    check("validate_skills.py", r.returncode == 0, r.stdout + r.stderr)
    check("validator reports skill count", bool(re.search(r"skills: \d+", r.stdout)), r.stdout)

    # 3. Local links.
    r = run([PY, "scripts/check_links.py"])
    check("check_links.py", r.returncode == 0, r.stdout + r.stderr)

    # 4. Secrets.
    r = run([PY, "scripts/scan_secrets.py"])
    check("scan_secrets.py", r.returncode == 0, r.stdout + r.stderr)

    # 5. Index freshness.
    r = run([PY, "scripts/build_index.py", "--check"])
    check("build_index.py --check", r.returncode == 0, r.stdout + r.stderr)

    # 6. Structural expectations.
    skills_dir = os.path.join(ROOT, ".opencode", "skills")
    skills = [d for d in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, d))]
    check("at least 30 skills present", len(skills) >= 30, f"found {len(skills)}")
    imported = [d for d in skills if os.path.exists(os.path.join(skills_dir, d, "UPSTREAM.md"))]
    check("imports have provenance", len(imported) >= 1, f"found {len(imported)}")
    for d in skills:
        md = os.path.join(skills_dir, d, "SKILL.md")
        check(f"{d}/SKILL.md exists", os.path.isfile(md))

    # 6b. model-lab standalone module structure.
    ml = os.path.join(ROOT, "model-lab")
    check("model-lab/SKILL.md exists", os.path.isfile(os.path.join(ml, "SKILL.md")))
    for sub in ("references", "scripts", "templates"):
        d = os.path.join(ml, sub)
        check(f"model-lab/{sub} exists", os.path.isdir(d))
    for name in ("hardware-requirements.md", "model-catalog.md",
                  "evaluation-procedures.md", "experiment-guide.md"):
        check(f"model-lab/references/{name} exists",
              os.path.isfile(os.path.join(ml, "references", name)))
    for name in ("check_deps.py", "discover_models.py", "prepare_experiment.py"):
        check(f"model-lab/scripts/{name} exists",
              os.path.isfile(os.path.join(ml, "scripts", name)))
    for name in ("experiment-config.toml", "probes.md", "experiment-record.md"):
        check(f"model-lab/templates/{name} exists",
              os.path.isfile(os.path.join(ml, "templates", name)))
    check("model-lab is not inside .opencode/skills (kept separate)",
          not os.path.exists(os.path.join(skills_dir, "model-lab")))

    # 7. Negative test: validator must reject a broken skill.
    tmp = tempfile.mkdtemp(prefix="devcore-test-")
    try:
        fake_root = os.path.join(tmp, "repo")
        fake_skills = os.path.join(fake_root, ".opencode", "skills", "Bad Skill")
        os.makedirs(fake_skills)
        open(os.path.join(fake_skills, "SKILL.md"), "w").write("no frontmatter here\n")
        shutil.copy(os.path.join(ROOT, "scripts", "validate_skills.py"), fake_root)
        r = run([PY, "validate_skills.py"], cwd=fake_root)
        check("validator rejects malformed skill", r.returncode == 1, r.stdout)
        check("validator explains the failure", "FAIL" in r.stdout, r.stdout)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print(f"\n{passes} passed, {len(failures)} failed")
    if failures:
        print("failing tests: " + ", ".join(failures))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
