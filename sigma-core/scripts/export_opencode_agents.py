#!/usr/bin/env python3
"""Generate OpenCode subagent definitions from the SIGMA role catalogue.

Run from sigma-core:  python3 scripts/export_opencode_agents.py
Output:               opencode/agents/sigma-<role>.md
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sigma.agents.roles import ROLES  # noqa: E402

TARGET = ROOT / "opencode" / "agents"

TEMPLATE = """---
description: {description}
mode: subagent
temperature: 0.1
---

{body}

Acceptance criteria:
{acceptance}

When a task needs durable state, model routing, memory or evidence, use the
SIGMA runtime (`python3 -m sigma --help`) instead of improvising its storage.
Never claim a check passed without the command and its output.
"""


def main() -> int:
    TARGET.mkdir(parents=True, exist_ok=True)
    for role in ROLES:
        description = f"SIGMA {role.name}: {role.mission}"
        if len(description) > 1024:
            description = description[:1021] + "..."
        body = role.system_prompt()
        acceptance = "\n".join(f"- {item}" for item in role.acceptance)
        path = TARGET / f"sigma-{role.id}.md"
        path.write_text(TEMPLATE.format(description=description, body=body, acceptance=acceptance), encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
