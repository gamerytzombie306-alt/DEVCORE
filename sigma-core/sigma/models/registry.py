"""Persistent model registry with capability profiles.

A model record describes what a model *can* do and where it runs. Numeric
quality scores are optional and must carry a source in ``notes``/``source_url``
when filled: an unmeasured score is None rather than a made-up number.
"""

from __future__ import annotations

import json
import re
import sqlite3
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any, Iterable

from ..db import connect, migrate
from ..util import read_json, utc_now

MIGRATIONS = [
    """
    CREATE TABLE models (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        provider TEXT NOT NULL,
        version TEXT NOT NULL DEFAULT '',
        context_window INTEGER NOT NULL DEFAULT 0,
        max_output INTEGER NOT NULL DEFAULT 0,
        supports_tools INTEGER NOT NULL DEFAULT 0,
        supports_vision INTEGER NOT NULL DEFAULT 0,
        reasoning REAL,
        coding REAL,
        latency_class TEXT NOT NULL DEFAULT 'standard',
        cost_input REAL NOT NULL DEFAULT 0,
        cost_output REAL NOT NULL DEFAULT 0,
        license TEXT NOT NULL DEFAULT '',
        local INTEGER NOT NULL DEFAULT 0,
        status TEXT NOT NULL DEFAULT 'unverified',
        source_url TEXT NOT NULL DEFAULT '',
        notes TEXT NOT NULL DEFAULT '',
        updated_at TEXT NOT NULL
    );
    CREATE TABLE model_checks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_id TEXT NOT NULL REFERENCES models(id) ON DELETE CASCADE,
        checked_at TEXT NOT NULL,
        ok INTEGER NOT NULL,
        latency_ms INTEGER,
        error TEXT NOT NULL DEFAULT ''
    );
    """
]

STATUSES = ("available", "unverified", "unavailable")
LATENCY_CLASSES = ("fast", "standard", "slow")
_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@+\-]{0,127}$")


@dataclass(frozen=True)
class ModelRecord:
    id: str
    name: str
    provider: str
    version: str = ""
    context_window: int = 0
    max_output: int = 0
    supports_tools: bool = False
    supports_vision: bool = False
    reasoning: float | None = None
    coding: float | None = None
    latency_class: str = "standard"
    cost_input: float = 0.0
    cost_output: float = 0.0
    license: str = ""
    local: bool = False
    status: str = "unverified"
    source_url: str = ""
    notes: str = ""
    updated_at: str = ""

    def validate(self) -> None:
        if not _ID_RE.match(self.id):
            raise ValueError(f"invalid model id: {self.id!r}")
        if not self.name.strip():
            raise ValueError("model name must not be empty")
        if not self.provider.strip():
            raise ValueError("model provider must not be empty")
        if self.status not in STATUSES:
            raise ValueError(f"invalid status {self.status!r}; expected one of {STATUSES}")
        if self.latency_class not in LATENCY_CLASSES:
            raise ValueError(f"invalid latency_class {self.latency_class!r}")
        if self.context_window < 0 or self.max_output < 0:
            raise ValueError("context_window and max_output must be >= 0")
        if self.max_output and self.context_window and self.max_output > self.context_window:
            raise ValueError("max_output cannot exceed context_window")
        for name, value in (("reasoning", self.reasoning), ("coding", self.coding)):
            if value is not None and not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} score must be within 0..1 or None")
        if self.cost_input < 0 or self.cost_output < 0:
            raise ValueError("costs must be >= 0")
        if self.cost_input or self.cost_output:
            if self.status == "available" and not self.source_url:
                raise ValueError("priced models need a source_url for their pricing")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ModelRecord":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        unknown = set(data) - known
        if unknown:
            raise ValueError(f"unknown model fields: {sorted(unknown)}")
        record = cls(**data)
        record.validate()
        return record


class ModelRegistry:
    def __init__(self, db_path: str | Path) -> None:
        self.path = Path(db_path)
        self._db: sqlite3.Connection = connect(self.path)
        migrate(self._db, MIGRATIONS, component="models")

    def close(self) -> None:
        self._db.close()

    def __enter__(self) -> "ModelRegistry":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    # -- CRUD ---------------------------------------------------------------
    def upsert(self, record: ModelRecord) -> ModelRecord:
        record = replace(record, updated_at=record.updated_at or utc_now())
        record.validate()
        self._db.execute(
            """
            INSERT INTO models (id, name, provider, version, context_window, max_output,
                supports_tools, supports_vision, reasoning, coding, latency_class,
                cost_input, cost_output, license, local, status, source_url, notes, updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(id) DO UPDATE SET
                name=excluded.name, provider=excluded.provider, version=excluded.version,
                context_window=excluded.context_window, max_output=excluded.max_output,
                supports_tools=excluded.supports_tools, supports_vision=excluded.supports_vision,
                reasoning=excluded.reasoning, coding=excluded.coding,
                latency_class=excluded.latency_class, cost_input=excluded.cost_input,
                cost_output=excluded.cost_output, license=excluded.license,
                local=excluded.local, status=excluded.status, source_url=excluded.source_url,
                notes=excluded.notes, updated_at=excluded.updated_at
            """,
            (
                record.id, record.name, record.provider, record.version,
                record.context_window, record.max_output,
                int(record.supports_tools), int(record.supports_vision),
                record.reasoning, record.coding, record.latency_class,
                record.cost_input, record.cost_output, record.license,
                int(record.local), record.status, record.source_url,
                record.notes, record.updated_at,
            ),
        )
        self._db.commit()
        return record

    def get(self, model_id: str) -> ModelRecord | None:
        row = self._db.execute("SELECT * FROM models WHERE id = ?", (model_id,)).fetchone()
        return _row_to_record(row) if row else None

    def list(
        self,
        *,
        provider: str | None = None,
        status: str | None = None,
        local: bool | None = None,
        supports_tools: bool | None = None,
        supports_vision: bool | None = None,
    ) -> list[ModelRecord]:
        clauses: list[str] = []
        params: list[Any] = []
        if provider is not None:
            clauses.append("provider = ?"); params.append(provider)
        if status is not None:
            clauses.append("status = ?"); params.append(status)
        if local is not None:
            clauses.append("local = ?"); params.append(int(local))
        if supports_tools is not None:
            clauses.append("supports_tools = ?"); params.append(int(supports_tools))
        if supports_vision is not None:
            clauses.append("supports_vision = ?"); params.append(int(supports_vision))
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self._db.execute(f"SELECT * FROM models{where} ORDER BY id", params).fetchall()
        return [_row_to_record(row) for row in rows]

    def remove(self, model_id: str) -> bool:
        cursor = self._db.execute("DELETE FROM models WHERE id = ?", (model_id,))
        self._db.commit()
        return cursor.rowcount > 0

    def count(self) -> int:
        return int(self._db.execute("SELECT COUNT(*) FROM models").fetchone()[0])

    # -- bulk ---------------------------------------------------------------
    def seed(self, data: Iterable[dict[str, Any] | ModelRecord] | dict[str, Any]) -> int:
        if isinstance(data, dict):
            data = data.get("models", [])
        records = [
            item if isinstance(item, ModelRecord) else ModelRecord.from_dict(dict(item))
            for item in data
        ]
        for record in records:
            self.upsert(record)
        return len(records)

    def seed_file(self, path: str | Path) -> int:
        data = read_json(path)
        if data is None:
            raise ValueError(f"could not read model registry seed file: {path}")
        return self.seed(data)

    def export(self) -> list[dict[str, Any]]:
        return [record.to_dict() for record in self.list()]

    def export_file(self, path: str | Path) -> Path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps({"models": self.export()}, indent=2) + "\n", encoding="utf-8")
        return target

    # -- availability checks -------------------------------------------------
    def record_check(self, model_id: str, *, ok: bool, latency_ms: int | None = None, error: str = "") -> None:
        if self.get(model_id) is None:
            raise KeyError(f"unknown model: {model_id}")
        self._db.execute(
            "INSERT INTO model_checks (model_id, checked_at, ok, latency_ms, error) VALUES (?,?,?,?,?)",
            (model_id, utc_now(), int(ok), latency_ms, error[:2000]),
        )
        self._db.commit()

    def checks(self, model_id: str, limit: int = 20) -> list[dict[str, Any]]:
        rows = self._db.execute(
            "SELECT * FROM model_checks WHERE model_id = ? ORDER BY id DESC LIMIT ?",
            (model_id, limit),
        ).fetchall()
        return [dict(row) for row in rows]


def _row_to_record(row: sqlite3.Row) -> ModelRecord:
    data = dict(row)
    data["supports_tools"] = bool(data["supports_tools"])
    data["supports_vision"] = bool(data["supports_vision"])
    data["local"] = bool(data["local"])
    return ModelRecord(**data)
