"""Shared test helpers.

Run from sigma-core:  python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


class TempDirTestCase(unittest.TestCase):
    def setUp(self) -> None:
        super().setUp()
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)


def run_cli(argv: list[str]) -> tuple[int, str, str]:
    from sigma.cli import main

    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


def write_skill(
    directory: Path,
    name: str = "demo-skill",
    *,
    description: str = "A demo skill used by the SIGMA test suite.",
    body: str = "# Demo\n\nDo the thing carefully.\n",
    extra_frontmatter: str = "license: MIT\ncompatibility: OpenCode\n",
) -> Path:
    skill_dir = directory / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    path = skill_dir / "SKILL.md"
    path.write_text(
        f"---\nname: {name}\ndescription: {description}\n{extra_frontmatter}---\n\n{body}",
        encoding="utf-8",
    )
    return skill_dir
