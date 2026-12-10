"""Capability status and evidence tracking.

The six status labels are ordered and evidence-gated: a capability cannot claim
a higher status than its recorded evidence supports. This is what keeps
"generated" from being reported as "tested" or "tested" as "benchmarked".
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

from ..db import connect, migrate
from ..util import new_id, utc_now


class CapabilityStatus(StrEnum):
    DESIGNED = "designed"
    IMPLEMENTED = "implemented"
    AUTOMATED_TESTED = "automated-tested"
    ENVIRONMENT_VERIFIED = "environment-verified"
    BENCHMARK_VERIFIED = "benchmark-verified"
    BLOCKED = "blocked"


STATUS_ORDER = {
    CapabilityStatus.DESIGNED: 0,
    CapabilityStatus.IMPLEMENTED: 1,
    CapabilityStatus.AUTOMATED_TESTED: 2,
    CapabilityStatus.ENVIRONMENT_VERIFIED: 3,
    CapabilityStatus.BENCHMARK_VERIFIED: 4,
    CapabilityStatus.BLOCKED: -1,
}

EVIDENCE_KINDS = ("test", "benchmark", "environment", "code", "manual")


@dataclass(frozen=True)
class Evidence:
    kind: str
    summary: str
    command: str = ""
    exit_code: int | None = None
    output_sha256: str = ""
    artifact: str = ""
    reproducible: bool = False
    id: str = ""
    created_at: str = ""

    def validate(self) -> None:
        if self.kind not in EVIDENCE_KINDS:
            raise ValueError(f"invalid evidence kind: {self.kind!r}")
        if not self.summary.strip():
            raise ValueError("evidence summary must not be empty")
        if self.kind in {"test", "benchmark", "environment"} and self.exit_code is None:
            raise ValueError(f"evidence of kind {self.kind!r} requires an exit_code")
        if self.exit_code is not None and self.exit_code != 0 and self.kind in {"test", "benchmark"}:
            # A failed run is still useful evidence, but it cannot prove success.
            pass

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "kind": self.kind,
            "summary": self.summary,
            "command": self.command,
            "exit_code": self.exit_code,
            "output_sha256": self.output_sha256,
            "artifact": self.artifact,
            "reproducible": self.reproducible,
            "created_at": self.created_at,
        }


@dataclass
class Capability:
    id: str
    name: str
    status: CapabilityStatus = CapabilityStatus.DESIGNED
    evidence_ids: list[str] = field(default_factory=list)
    notes: str = ""
    blocked_reason: str = ""
    updated_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "status": str(self.status),
            "evidence_ids": list(self.evidence_ids),
            "notes": self.notes,
            "blocked_reason": self.blocked_reason,
            "updated_at": self.updated_at,
        }


MIGRATIONS = [
    """
    CREATE TABLE evidence (
        id TEXT PRIMARY KEY,
        kind TEXT NOT NULL,
        summary TEXT NOT NULL,
        command TEXT NOT NULL DEFAULT '',
        exit_code INTEGER,
        output_sha256 TEXT NOT NULL DEFAULT '',
        artifact TEXT NOT NULL DEFAULT '',
        reproducible INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    );
    CREATE TABLE capabilities (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'designed',
        evidence_ids TEXT NOT NULL DEFAULT '[]',
        notes TEXT NOT NULL DEFAULT '',
        blocked_reason TEXT NOT NULL DEFAULT '',
        updated_at TEXT NOT NULL
    );
    """
]


class StatusRegistry:
    def __init__(self, db_path: str | Path) -> None:
        self._db: sqlite3.Connection = connect(Path(db_path))
        migrate(self._db, MIGRATIONS, component="verification")

    def close(self) -> None:
        self._db.close()

    def __enter__(self) -> "StatusRegistry":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    # -- evidence -----------------------------------------------------------
    def add_evidence(self, evidence: Evidence) -> Evidence:
        evidence.validate()
        record = Evidence(
            kind=evidence.kind,
            summary=evidence.summary,
            command=evidence.command,
            exit_code=evidence.exit_code,
            output_sha256=evidence.output_sha256,
            artifact=evidence.artifact,
            reproducible=evidence.reproducible,
            id=evidence.id or new_id("evd"),
            created_at=evidence.created_at or utc_now(),
        )
        self._db.execute(
            """INSERT INTO evidence (id, kind, summary, command, exit_code, output_sha256,
               artifact, reproducible, created_at) VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                record.id, record.kind, record.summary, record.command, record.exit_code,
                record.output_sha256, record.artifact, int(record.reproducible), record.created_at,
            ),
        )
        self._db.commit()
        return record

    def get_evidence(self, evidence_id: str) -> Evidence | None:
        row = self._db.execute("SELECT * FROM evidence WHERE id = ?", (evidence_id,)).fetchone()
        return _evidence(row) if row else None

    def list_evidence(self, kind: str | None = None, limit: int = 200) -> list[Evidence]:
        if kind:
            rows = self._db.execute(
                "SELECT * FROM evidence WHERE kind = ? ORDER BY created_at DESC LIMIT ?", (kind, limit)
            ).fetchall()
        else:
            rows = self._db.execute(
                "SELECT * FROM evidence ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [_evidence(row) for row in rows]

    # -- capabilities -------------------------------------------------------
    def register(self, capability_id: str, name: str, *, notes: str = "") -> Capability:
        self._db.execute(
            """INSERT INTO capabilities (id, name, status, evidence_ids, notes, blocked_reason, updated_at)
               VALUES (?,?,?,?,?,?,?)
               ON CONFLICT(id) DO UPDATE SET name = excluded.name, updated_at = excluded.updated_at""",
            (capability_id, name, CapabilityStatus.DESIGNED.value, "[]", notes, "", utc_now()),
        )
        self._db.commit()
        return self.get(capability_id)  # type: ignore[return-value]

    def get(self, capability_id: str) -> Capability | None:
        row = self._db.execute("SELECT * FROM capabilities WHERE id = ?", (capability_id,)).fetchone()
        return _capability(row) if row else None

    def list(self) -> list[Capability]:
        rows = self._db.execute("SELECT * FROM capabilities ORDER BY id").fetchall()
        return [_capability(row) for row in rows]

    def set_status(
        self,
        capability_id: str,
        status: CapabilityStatus,
        *,
        evidence_ids: list[str] | None = None,
        blocked_reason: str = "",
        notes: str | None = None,
    ) -> Capability:
        capability = self.get(capability_id)
        if capability is None:
            raise KeyError(f"unknown capability: {capability_id}")
        evidence = capability.evidence_ids if evidence_ids is None else list(evidence_ids)
        self._check_claim(status, evidence, blocked_reason)
        self._db.execute(
            """UPDATE capabilities SET status = ?, evidence_ids = ?, blocked_reason = ?,
               notes = COALESCE(?, notes), updated_at = ? WHERE id = ?""",
            (status.value, json.dumps(evidence), blocked_reason, notes, utc_now(), capability_id),
        )
        self._db.commit()
        return self.get(capability_id)  # type: ignore[return-value]

    def _check_claim(self, status: CapabilityStatus, evidence_ids: list[str], blocked_reason: str) -> None:
        records: list[Evidence] = []
        for evidence_id in evidence_ids:
            record = self.get_evidence(evidence_id)
            if record is None:
                raise ValueError(f"evidence {evidence_id!r} is not recorded")
            records.append(record)
        if status == CapabilityStatus.BLOCKED:
            if not blocked_reason.strip():
                raise ValueError("BLOCKED requires a blocked_reason")
            return
        if status == CapabilityStatus.DESIGNED:
            return
        if not records:
            raise ValueError(f"{status.value} requires evidence")
        if status == CapabilityStatus.IMPLEMENTED:
            if not any(r.kind in {"code", "manual"} for r in records):
                raise ValueError("IMPLEMENTED requires code or manual evidence")
        elif status == CapabilityStatus.AUTOMATED_TESTED:
            if not any(r.kind == "test" and r.exit_code == 0 for r in records):
                raise ValueError("AUTOMATED_TESTED requires a passing test evidence (exit_code 0)")
        elif status == CapabilityStatus.ENVIRONMENT_VERIFIED:
            if not any(r.kind == "environment" and r.exit_code == 0 for r in records):
                raise ValueError("ENVIRONMENT_VERIFIED requires passing environment evidence")
        elif status == CapabilityStatus.BENCHMARK_VERIFIED:
            if not any(r.kind == "benchmark" and r.exit_code == 0 for r in records):
                raise ValueError("BENCHMARK_VERIFIED requires passing benchmark evidence")

    def report(self) -> dict[str, Any]:
        capabilities = self.list()
        by_status: dict[str, int] = {status.value: 0 for status in CapabilityStatus}
        for capability in capabilities:
            by_status[str(capability.status)] += 1
        return {"total": len(capabilities), "by_status": by_status, "capabilities": [c.to_dict() for c in capabilities]}

    def render_markdown(self) -> str:
        lines = ["| Capability | Status | Evidence | Notes |", "|---|---|---|---|"]
        for capability in self.list():
            evidence = ", ".join(capability.evidence_ids) or "-"
            notes = capability.blocked_reason or capability.notes or ""
            lines.append(f"| {capability.name} | {capability.status} | {evidence} | {notes} |")
        return "\n".join(lines)


def _evidence(row: sqlite3.Row) -> Evidence:
    data = dict(row)
    data["reproducible"] = bool(data["reproducible"])
    return Evidence(**data)


def _capability(row: sqlite3.Row) -> Capability:
    data = dict(row)
    data["status"] = CapabilityStatus(data["status"])
    data["evidence_ids"] = json.loads(data["evidence_ids"] or "[]")
    return Capability(**data)
