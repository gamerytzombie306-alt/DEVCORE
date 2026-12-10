"""Installed-skill registry with audit records and performance tracking."""

from __future__ import annotations

import json
import shutil
import sqlite3
from pathlib import Path
from typing import Any

from ..db import connect, migrate
from ..util import utc_now
from .validator import SkillAudit

MIGRATIONS = [
    """
    CREATE TABLE skills (
        name TEXT PRIMARY KEY,
        path TEXT NOT NULL,
        version TEXT NOT NULL DEFAULT '',
        source TEXT NOT NULL DEFAULT '',
        sha256 TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'enabled',
        audit TEXT NOT NULL DEFAULT '{}',
        installed_at TEXT NOT NULL,
        last_audit_at TEXT NOT NULL,
        runs INTEGER NOT NULL DEFAULT 0,
        successes INTEGER NOT NULL DEFAULT 0,
        failures INTEGER NOT NULL DEFAULT 0
    );
    """
]

STATUSES = ("enabled", "disabled", "quarantined")
CONFIRM_QUARANTINE = "install-quarantined"


class SkillRejected(RuntimeError):
    pass


class SkillRegistry:
    def __init__(self, db_path: str | Path) -> None:
        self._db: sqlite3.Connection = connect(Path(db_path))
        migrate(self._db, MIGRATIONS, component="skills")

    def close(self) -> None:
        self._db.close()

    def install(
        self,
        audit: SkillAudit,
        *,
        dest_dir: str | Path | None = None,
        force: bool = False,
        confirm: str = "",
        source: str = "",
    ) -> dict[str, Any]:
        """Record (and optionally copy) an audited skill.

        Skills that need review require ``force=True``; quarantined skills also
        require the explicit confirmation string. Nothing is ever installed
        silently.
        """
        if audit.status == "quarantine":
            if not force or confirm != CONFIRM_QUARANTINE:
                raise SkillRejected(
                    f"{audit.manifest.name}: quarantined ({audit.counts()}); "
                    f"pass force=True and confirm={CONFIRM_QUARANTINE!r} to override"
                )
        elif audit.status == "review" and not force:
            raise SkillRejected(f"{audit.manifest.name}: needs review ({audit.counts()}); pass force=True after reviewing")

        install_path = audit.manifest.directory
        if dest_dir is not None:
            if install_path is None:
                raise SkillRejected("skill has no directory to copy")
            destination = Path(dest_dir).expanduser() / audit.manifest.name
            if destination.exists():
                raise SkillRejected(f"destination already exists: {destination}")
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(install_path, destination, symlinks=False)
            install_path = destination

        now = utc_now()
        self._db.execute(
            """INSERT INTO skills (name, path, version, source, sha256, status, audit,
                 installed_at, last_audit_at)
               VALUES (?,?,?,?,?,?,?,?,?)
               ON CONFLICT(name) DO UPDATE SET
                 path=excluded.path, version=excluded.version, source=excluded.source,
                 sha256=excluded.sha256, status=excluded.status, audit=excluded.audit,
                 last_audit_at=excluded.last_audit_at""",
            (
                audit.manifest.name,
                str(install_path) if install_path else "",
                str(audit.manifest.metadata.get("devcore/version") or audit.manifest.metadata.get("version") or ""),
                source,
                audit.manifest.sha256,
                "enabled" if audit.status == "approved" else ("quarantined" if audit.status == "quarantine" else "enabled"),
                json.dumps(audit.to_dict()),
                now,
                now,
            ),
        )
        self._db.commit()
        return self.get(audit.manifest.name) or {}

    def get(self, name: str) -> dict[str, Any] | None:
        row = self._db.execute("SELECT * FROM skills WHERE name = ?", (name,)).fetchone()
        return _row(row) if row else None

    def list(self, *, status: str | None = None) -> list[dict[str, Any]]:
        if status is not None and status not in STATUSES:
            raise ValueError(f"invalid status {status!r}")
        rows = (
            self._db.execute("SELECT * FROM skills WHERE status = ? ORDER BY name", (status,)).fetchall()
            if status
            else self._db.execute("SELECT * FROM skills ORDER BY name").fetchall()
        )
        return [_row(row) for row in rows]

    def set_status(self, name: str, status: str) -> dict[str, Any]:
        if status not in STATUSES:
            raise ValueError(f"invalid status {status!r}")
        cursor = self._db.execute("UPDATE skills SET status = ? WHERE name = ?", (status, name))
        self._db.commit()
        if cursor.rowcount == 0:
            raise KeyError(f"unknown skill: {name}")
        return self.get(name) or {}

    def uninstall(self, name: str) -> bool:
        cursor = self._db.execute("DELETE FROM skills WHERE name = ?", (name,))
        self._db.commit()
        return cursor.rowcount > 0

    def record_run(self, name: str, ok: bool, detail: str = "") -> None:
        if self.get(name) is None:
            raise KeyError(f"unknown skill: {name}")
        self._db.execute(
            """UPDATE skills SET runs = runs + 1, successes = successes + ?,
               failures = failures + ? WHERE name = ?""",
            (1 if ok else 0, 0 if ok else 1, name),
        )
        self._db.commit()

    def performance(self, name: str) -> dict[str, Any]:
        row = self.get(name)
        if row is None:
            raise KeyError(f"unknown skill: {name}")
        runs = int(row["runs"])
        successes = int(row["successes"])
        return {
            "name": name,
            "runs": runs,
            "successes": successes,
            "failures": int(row["failures"]),
            "score": round((successes + 1) / (runs + 2), 4),
        }


def _row(row: sqlite3.Row) -> dict[str, Any]:
    data = dict(row)
    try:
        data["audit"] = json.loads(data.get("audit") or "{}")
    except json.JSONDecodeError:
        data["audit"] = {}
    return data
