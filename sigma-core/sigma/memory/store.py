"""Layered persistent memory with versioning, search and secret rejection.

Layers are deliberately separate so user preferences never get mixed with
verified project knowledge or failure records. Every update keeps the previous
version. Credentials are rejected before they reach the database.
"""

from __future__ import annotations

import json
import re
import sqlite3
import threading
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any, Iterable

from ..db import connect, migrate, transaction
from ..security.secrets import assert_clean, redact
from ..util import new_id, utc_now


class MemoryLayer(StrEnum):
    USER_PREFERENCE = "user_preference"
    PROJECT = "project"
    DECISION = "decision"
    TASK_HISTORY = "task_history"
    KNOWLEDGE = "knowledge"
    FAILURE = "failure"
    SKILL_REGISTRY = "skill_registry"
    MODEL_PERFORMANCE = "model_performance"


SCOPES = ("global", "project", "session")
_KEY_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}$")

MIGRATIONS = [
    """
    CREATE TABLE memories (
        id TEXT PRIMARY KEY,
        layer TEXT NOT NULL,
        key TEXT NOT NULL,
        content TEXT NOT NULL,
        tags TEXT NOT NULL DEFAULT '',
        scope TEXT NOT NULL DEFAULT 'project',
        confidence REAL NOT NULL DEFAULT 0.8,
        source TEXT NOT NULL DEFAULT '',
        version INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        deleted INTEGER NOT NULL DEFAULT 0,
        UNIQUE(layer, key)
    );
    CREATE TABLE memory_versions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        memory_id TEXT NOT NULL,
        version INTEGER NOT NULL,
        content TEXT NOT NULL,
        changed_at TEXT NOT NULL,
        reason TEXT NOT NULL DEFAULT ''
    );
    CREATE VIRTUAL TABLE memories_fts USING fts5(
        memory_id UNINDEXED, key, content, tags
    );
    CREATE INDEX idx_memories_layer ON memories(layer);
    CREATE INDEX idx_memories_scope ON memories(scope);
    """
]


@dataclass
class Memory:
    id: str
    layer: str
    key: str
    content: str
    tags: str = ""
    scope: str = "project"
    confidence: float = 0.8
    source: str = ""
    version: int = 1
    created_at: str = ""
    updated_at: str = ""
    deleted: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _row(row: sqlite3.Row) -> Memory:
    data = dict(row)
    data["deleted"] = bool(data["deleted"])
    return Memory(**data)


def _fts_query(query: str) -> str:
    """Quote user input so FTS5 operators cannot cause syntax errors."""
    tokens = re.findall(r"[A-Za-z0-9_.:/-]+", query or "")
    if not tokens:
        return ""
    return " AND ".join(f'"{token.replace(chr(34), chr(34) * 2)}"*' for token in tokens)


class MemoryStore:
    def __init__(self, db_path: str | Path) -> None:
        self._db: sqlite3.Connection = connect(Path(db_path))
        migrate(self._db, MIGRATIONS, component="memory")
        self._lock = threading.RLock()

    def close(self) -> None:
        with self._lock:
            self._db.close()

    def __enter__(self) -> "MemoryStore":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    # -- writes -------------------------------------------------------------
    def put(
        self,
        layer: MemoryLayer | str,
        key: str,
        content: str,
        *,
        tags: Iterable[str] = (),
        scope: str = "project",
        confidence: float = 0.8,
        source: str = "",
        reason: str = "",
    ) -> Memory:
        layer_value = str(layer)
        if layer_value not in {item.value for item in MemoryLayer}:
            raise ValueError(f"unknown memory layer: {layer_value!r}")
        if not _KEY_RE.match(key):
            raise ValueError(f"invalid memory key: {key!r}")
        if scope not in SCOPES:
            raise ValueError(f"invalid scope: {scope!r}")
        if not 0.0 <= confidence <= 1.0:
            raise ValueError("confidence must be within 0..1")
        if not content.strip():
            raise ValueError("memory content must not be empty")
        # Hard rule: no credentials in ordinary memory.
        assert_clean(content, "memory content")
        assert_clean(key, "memory key")
        assert_clean(source, "memory source")

        tag_text = ",".join(sorted({tag.strip() for tag in tags if tag.strip()}))
        now = utc_now()
        with self._lock, transaction(self._db):
            existing = self._db.execute(
                "SELECT * FROM memories WHERE layer = ? AND key = ?", (layer_value, key)
            ).fetchone()
            if existing is None:
                memory_id = new_id("mem")
                self._db.execute(
                    """INSERT INTO memories (id, layer, key, content, tags, scope, confidence,
                       source, version, created_at, updated_at, deleted)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,0)""",
                    (memory_id, layer_value, key, content, tag_text, scope, confidence, source, 1, now, now),
                )
                version = 1
            else:
                memory_id = existing["id"]
                version = int(existing["version"]) + 1
                self._db.execute(
                    "INSERT INTO memory_versions (memory_id, version, content, changed_at, reason) VALUES (?,?,?,?,?)",
                    (memory_id, existing["version"], existing["content"], now, reason or "updated"),
                )
                self._db.execute(
                    """UPDATE memories SET content = ?, tags = ?, scope = ?, confidence = ?, source = ?,
                       version = ?, updated_at = ?, deleted = 0 WHERE id = ?""",
                    (content, tag_text, scope, confidence, source, version, now, memory_id),
                )
            self._db.execute("DELETE FROM memories_fts WHERE memory_id = ?", (memory_id,))
            self._db.execute(
                "INSERT INTO memories_fts (memory_id, key, content, tags) VALUES (?,?,?,?)",
                (memory_id, key, content, tag_text),
            )
        return self.get(layer_value, key)  # type: ignore[return-value]

    def forget(self, layer: MemoryLayer | str, key: str) -> bool:
        with self._lock, transaction(self._db):
            row = self._db.execute(
                "SELECT id FROM memories WHERE layer = ? AND key = ? AND deleted = 0", (str(layer), key)
            ).fetchone()
            if row is None:
                return False
            self._db.execute("UPDATE memories SET deleted = 1, updated_at = ? WHERE id = ?", (utc_now(), row["id"]))
            self._db.execute("DELETE FROM memories_fts WHERE memory_id = ?", (row["id"],))
        return True

    def purge(self, layer: MemoryLayer | str, key: str) -> bool:
        with self._lock, transaction(self._db):
            row = self._db.execute(
                "SELECT id FROM memories WHERE layer = ? AND key = ?", (str(layer), key)
            ).fetchone()
            if row is None:
                return False
            self._db.execute("DELETE FROM memories_fts WHERE memory_id = ?", (row["id"],))
            self._db.execute("DELETE FROM memory_versions WHERE memory_id = ?", (row["id"],))
            self._db.execute("DELETE FROM memories WHERE id = ?", (row["id"],))
        return True

    # -- reads --------------------------------------------------------------
    def get(self, layer: MemoryLayer | str, key: str, *, include_deleted: bool = False) -> Memory | None:
        clause = "" if include_deleted else " AND deleted = 0"
        with self._lock:
            row = self._db.execute(
                f"SELECT * FROM memories WHERE layer = ? AND key = ?{clause}", (str(layer), key)
            ).fetchone()
        return _row(row) if row else None

    def get_by_id(self, memory_id: str) -> Memory | None:
        with self._lock:
            row = self._db.execute("SELECT * FROM memories WHERE id = ?", (memory_id,)).fetchone()
        return _row(row) if row else None

    def list(
        self,
        *,
        layer: MemoryLayer | str | None = None,
        scope: str | None = None,
        include_deleted: bool = False,
        limit: int = 100,
    ) -> list[Memory]:
        clauses: list[str] = []
        params: list[Any] = []
        if layer is not None:
            clauses.append("layer = ?"); params.append(str(layer))
        if scope is not None:
            clauses.append("scope = ?"); params.append(scope)
        if not include_deleted:
            clauses.append("deleted = 0")
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        params.append(limit)
        with self._lock:
            rows = self._db.execute(
                f"SELECT * FROM memories{where} ORDER BY updated_at DESC, id LIMIT ?", params
            ).fetchall()
        return [_row(row) for row in rows]

    def search(
        self,
        query: str,
        *,
        layer: MemoryLayer | str | None = None,
        limit: int = 10,
    ) -> list[Memory]:
        match = _fts_query(query)
        if not match:
            return []
        sql = """SELECT m.* FROM memories_fts f JOIN memories m ON m.id = f.memory_id
                 WHERE memories_fts MATCH ? AND m.deleted = 0"""
        params: list[Any] = [match]
        if layer is not None:
            sql += " AND m.layer = ?"
            params.append(str(layer))
        sql += " ORDER BY rank LIMIT ?"
        params.append(limit)
        with self._lock:
            try:
                rows = self._db.execute(sql, params).fetchall()
            except sqlite3.OperationalError:
                return []
        return [_row(row) for row in rows]

    def history(self, memory_id: str) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._db.execute(
                "SELECT version, content, changed_at, reason FROM memory_versions WHERE memory_id = ? ORDER BY version",
                (memory_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def stats(self) -> dict[str, int]:
        with self._lock:
            rows = self._db.execute(
                "SELECT layer, COUNT(*) FROM memories WHERE deleted = 0 GROUP BY layer"
            ).fetchall()
        counts = {layer.value: 0 for layer in MemoryLayer}
        for layer, count in rows:
            counts[str(layer)] = int(count)
        counts["total"] = sum(counts.values())
        return counts

    # -- portability --------------------------------------------------------
    def export(self, *, include_deleted: bool = False) -> dict[str, Any]:
        memories = [memory.to_dict() for memory in self.list(limit=100000, include_deleted=include_deleted)]
        return {"format": "sigma-memory-v1", "exported_at": utc_now(), "memories": memories}

    def export_json(self, path: str | Path) -> Path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(self.export(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return target

    def import_json(self, path: str | Path, *, overwrite: bool = False) -> dict[str, int]:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        imported = skipped = 0
        for item in data.get("memories", []):
            layer, key = item.get("layer"), item.get("key")
            if not layer or not key:
                skipped += 1
                continue
            if self.get(layer, key) is not None and not overwrite:
                skipped += 1
                continue
            self.put(
                layer,
                key,
                item["content"],
                tags=item.get("tags", "").split(",") if item.get("tags") else (),
                scope=item.get("scope", "project"),
                confidence=float(item.get("confidence", 0.8)),
                source=redact(str(item.get("source", ""))),
                reason="imported",
            )
            imported += 1
        return {"imported": imported, "skipped": skipped}
