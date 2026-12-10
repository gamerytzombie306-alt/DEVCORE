"""Task persistence: a durable task graph in SQLite.

Every state change is an event, so a run can be audited and resumed after a
crash or an application restart.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

from ..db import connect, migrate, transaction
from ..util import new_id, utc_now


class TaskStatus(StrEnum):
    PENDING = "pending"
    READY = "ready"
    RUNNING = "running"
    BLOCKED = "blocked"
    PAUSED = "paused"
    DONE = "done"
    FAILED = "failed"
    CANCELLED = "cancelled"


TERMINAL = {TaskStatus.DONE, TaskStatus.FAILED, TaskStatus.CANCELLED}
ACTIVE = {TaskStatus.PENDING, TaskStatus.READY, TaskStatus.RUNNING, TaskStatus.PAUSED}
SUCCESSFUL = {TaskStatus.DONE}


MIGRATIONS = [
    """
    CREATE TABLE tasks (
        id TEXT PRIMARY KEY,
        parent_id TEXT REFERENCES tasks(id) ON DELETE CASCADE,
        title TEXT NOT NULL,
        description TEXT NOT NULL DEFAULT '',
        role TEXT NOT NULL DEFAULT 'general',
        status TEXT NOT NULL DEFAULT 'pending',
        priority INTEGER NOT NULL DEFAULT 0,
        attempts INTEGER NOT NULL DEFAULT 0,
        max_attempts INTEGER NOT NULL DEFAULT 2,
        assigned_model TEXT,
        skill TEXT,
        result TEXT,
        error TEXT,
        metadata TEXT NOT NULL DEFAULT '{}',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        started_at TEXT,
        finished_at TEXT
    );
    CREATE TABLE task_deps (
        task_id TEXT NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
        depends_on TEXT NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
        PRIMARY KEY (task_id, depends_on)
    );
    CREATE TABLE task_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task_id TEXT NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
        event TEXT NOT NULL,
        detail TEXT NOT NULL DEFAULT '',
        at TEXT NOT NULL
    );
    CREATE TABLE checkpoints (
        key TEXT PRIMARY KEY,
        data TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    CREATE INDEX idx_tasks_status ON tasks(status);
    CREATE INDEX idx_tasks_parent ON tasks(parent_id);
    CREATE INDEX idx_task_deps_dep ON task_deps(depends_on);
    CREATE INDEX idx_task_events_task ON task_events(task_id, id);
    """
]


@dataclass
class Task:
    id: str
    title: str
    description: str = ""
    role: str = "general"
    status: TaskStatus = TaskStatus.PENDING
    priority: int = 0
    parent_id: str | None = None
    attempts: int = 0
    max_attempts: int = 2
    assigned_model: str | None = None
    skill: str | None = None
    result: dict[str, Any] | None = None
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: str = ""
    updated_at: str = ""
    started_at: str | None = None
    finished_at: str | None = None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["status"] = str(self.status)
        return data


def _row_to_task(row: sqlite3.Row) -> Task:
    data = dict(row)
    data["status"] = TaskStatus(data["status"])
    for key in ("result", "metadata"):
        raw = data.get(key)
        data[key] = json.loads(raw) if raw else ({} if key == "metadata" else None)
    return Task(**data)


class TaskStore:
    def __init__(self, db_path: str | Path) -> None:
        self.path = Path(db_path)
        self._db: sqlite3.Connection = connect(self.path)
        migrate(self._db, MIGRATIONS, component="tasks")
        self._lock = threading.RLock()

    def close(self) -> None:
        with self._lock:
            self._db.close()

    def __enter__(self) -> "TaskStore":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    # -- creation -----------------------------------------------------------
    def create_task(
        self,
        title: str,
        *,
        description: str = "",
        role: str = "general",
        parent_id: str | None = None,
        priority: int = 0,
        max_attempts: int = 2,
        assigned_model: str | None = None,
        skill: str | None = None,
        metadata: dict[str, Any] | None = None,
        task_id: str | None = None,
        status: TaskStatus = TaskStatus.PENDING,
    ) -> Task:
        if not title.strip():
            raise ValueError("task title must not be empty")
        if max_attempts < 1:
            raise ValueError("max_attempts must be >= 1")
        if parent_id is not None and self.get(parent_id) is None:
            raise KeyError(f"unknown parent task: {parent_id}")
        now = utc_now()
        task = Task(
            id=task_id or new_id("tsk"),
            title=title.strip(),
            description=description,
            role=role,
            status=status,
            priority=priority,
            parent_id=parent_id,
            max_attempts=max_attempts,
            assigned_model=assigned_model,
            skill=skill,
            metadata=metadata or {},
            created_at=now,
            updated_at=now,
        )
        with self._lock, transaction(self._db):
            self._db.execute(
                """INSERT INTO tasks (id, parent_id, title, description, role, status, priority,
                   attempts, max_attempts, assigned_model, skill, result, error, metadata,
                   created_at, updated_at, started_at, finished_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    task.id, task.parent_id, task.title, task.description, task.role,
                    task.status.value, task.priority, task.attempts, task.max_attempts,
                    task.assigned_model, task.skill, None, None, json.dumps(task.metadata),
                    task.created_at, task.updated_at, None, None,
                ),
            )
            self._event(task.id, "created", f"role={task.role}")
        return task

    def get(self, task_id: str) -> Task | None:
        with self._lock:
            row = self._db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_task(row) if row else None

    def require(self, task_id: str) -> Task:
        task = self.get(task_id)
        if task is None:
            raise KeyError(f"unknown task: {task_id}")
        return task

    def list(
        self,
        *,
        status: TaskStatus | None = None,
        parent_id: str | None = None,
        limit: int = 100,
    ) -> list[Task]:
        clauses: list[str] = []
        params: list[Any] = []
        if status is not None:
            clauses.append("status = ?"); params.append(str(status))
        if parent_id is not None:
            clauses.append("parent_id = ?"); params.append(parent_id)
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        params.append(limit)
        with self._lock:
            rows = self._db.execute(
                f"SELECT * FROM tasks{where} ORDER BY priority DESC, created_at ASC, id ASC LIMIT ?",
                params,
            ).fetchall()
        return [_row_to_task(row) for row in rows]

    def children(self, parent_id: str) -> list[Task]:
        return self.list(parent_id=parent_id, limit=1000)

    # -- state changes ------------------------------------------------------
    def update(
        self,
        task_id: str,
        *,
        status: TaskStatus | None = None,
        result: dict[str, Any] | None = None,
        error: str | None = None,
        assigned_model: str | None = None,
        increment_attempts: bool = False,
        start: bool = False,
        finish: bool = False,
    ) -> Task:
        task = self.require(task_id)
        now = utc_now()
        fields: dict[str, Any] = {"updated_at": now}
        if status is not None:
            fields["status"] = status.value
        if result is not None:
            fields["result"] = json.dumps(result)
        if error is not None:
            fields["error"] = error
        if assigned_model is not None:
            fields["assigned_model"] = assigned_model
        if increment_attempts:
            fields["attempts"] = task.attempts + 1
        if start:
            fields["started_at"] = task.started_at or now
        if finish:
            fields["finished_at"] = now
        assignments = ", ".join(f"{key} = ?" for key in fields)
        with self._lock, transaction(self._db):
            self._db.execute(
                f"UPDATE tasks SET {assignments} WHERE id = ?", (*fields.values(), task_id)
            )
        return self.require(task_id)

    def set_status(self, task_id: str, status: TaskStatus, *, error: str | None = None) -> Task:
        terminal = status in TERMINAL
        task = self.update(task_id, status=status, error=error, finish=terminal)
        self._event(task_id, "status", status.value + (f" ({error})" if error else ""))
        return task

    # -- dependencies -------------------------------------------------------
    def add_dependency(self, task_id: str, depends_on: str) -> None:
        if task_id == depends_on:
            raise ValueError("a task cannot depend on itself")
        self.require(task_id)
        self.require(depends_on)
        if self._reaches(depends_on, task_id):
            raise ValueError(f"dependency cycle: {task_id} -> {depends_on}")
        with self._lock, transaction(self._db):
            self._db.execute(
                "INSERT OR IGNORE INTO task_deps (task_id, depends_on) VALUES (?, ?)",
                (task_id, depends_on),
            )
        self._event(task_id, "dependency", depends_on)

    def _reaches(self, start: str, target: str) -> bool:
        """True if ``target`` is reachable from ``start`` following dependencies."""
        seen: set[str] = set()
        stack = [start]
        while stack:
            current = stack.pop()
            if current == target:
                return True
            if current in seen:
                continue
            seen.add(current)
            stack.extend(self.dependencies(current))
        return False

    def dependencies(self, task_id: str) -> list[str]:
        with self._lock:
            rows = self._db.execute(
                "SELECT depends_on FROM task_deps WHERE task_id = ? ORDER BY depends_on", (task_id,)
            ).fetchall()
        return [row[0] for row in rows]

    def dependents(self, task_id: str) -> list[str]:
        with self._lock:
            rows = self._db.execute(
                "SELECT task_id FROM task_deps WHERE depends_on = ? ORDER BY task_id", (task_id,)
            ).fetchall()
        return [row[0] for row in rows]

    def dependency_graph(self, root_id: str) -> dict[str, list[str]]:
        graph: dict[str, list[str]] = {}
        stack = [root_id]
        while stack:
            current = stack.pop()
            if current in graph:
                continue
            deps = self.dependencies(current)
            graph[current] = deps
            stack.extend(deps)
        return graph

    # -- readiness ----------------------------------------------------------
    def refresh_readiness(self, *, parent_id: str | None = None) -> dict[str, int]:
        """Promote pending tasks whose deps are done; block tasks with failed deps."""
        changed = {"ready": 0, "blocked": 0, "pending": 0}
        tasks = self.list(limit=100000) if parent_id is None else self.children(parent_id)
        for task in tasks:
            if task.status not in {TaskStatus.PENDING, TaskStatus.READY, TaskStatus.BLOCKED}:
                continue
            deps = [self.get(dep) for dep in self.dependencies(task.id)]
            if any(dep is None or dep.status in {TaskStatus.FAILED, TaskStatus.CANCELLED, TaskStatus.BLOCKED} for dep in deps):
                target = TaskStatus.BLOCKED
            elif all(dep.status in SUCCESSFUL for dep in deps):
                target = TaskStatus.READY
            else:
                target = TaskStatus.PENDING
            if task.status != target:
                self.update(task.id, status=target)
                self._event(task.id, "readiness", str(target))
                changed[target.value] = changed.get(target.value, 0) + 1
        return changed

    def ready_tasks(self, *, limit: int = 100, parent_id: str | None = None) -> list[Task]:
        self.refresh_readiness(parent_id=parent_id)
        tasks = self.list(status=TaskStatus.READY, limit=limit, parent_id=parent_id)
        return tasks

    # -- recovery -----------------------------------------------------------
    def recover_interrupted(self) -> list[str]:
        """Tasks left RUNNING by a crash are retried (or failed when out of attempts)."""
        recovered: list[str] = []
        for task in self.list(status=TaskStatus.RUNNING, limit=10000):
            attempts = task.attempts + 1
            if task.attempts < task.max_attempts:
                self.update(task.id, status=TaskStatus.READY, increment_attempts=True,
                            error="interrupted: process stopped while running; retrying")
                self._event(task.id, "recovered", "running -> ready")
            else:
                self.update(task.id, status=TaskStatus.FAILED, increment_attempts=True,
                            error="interrupted: process stopped while running; attempts exhausted",
                            finish=True)
                self._event(task.id, "recovered", "running -> failed (attempts exhausted)")
            recovered.append(task.id)
        return recovered

    # -- events & checkpoints ----------------------------------------------
    def _event(self, task_id: str, event: str, detail: str = "") -> None:
        self._db.execute(
            "INSERT INTO task_events (task_id, event, detail, at) VALUES (?,?,?,?)",
            (task_id, event, detail[:4000], utc_now()),
        )

    def log_event(self, task_id: str, event: str, detail: str = "") -> None:
        self.require(task_id)
        with self._lock:
            self._event(task_id, event, detail)

    def events(self, task_id: str, limit: int = 100) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._db.execute(
                "SELECT * FROM task_events WHERE task_id = ? ORDER BY id DESC LIMIT ?",
                (task_id, limit),
            ).fetchall()
        return [dict(row) for row in rows]

    def save_checkpoint(self, key: str, data: dict[str, Any]) -> None:
        with self._lock, transaction(self._db):
            self._db.execute(
                """INSERT INTO checkpoints (key, data, updated_at) VALUES (?,?,?)
                   ON CONFLICT(key) DO UPDATE SET data = excluded.data, updated_at = excluded.updated_at""",
                (key, json.dumps(data), utc_now()),
            )

    def checkpoint(self, key: str) -> dict[str, Any] | None:
        with self._lock:
            row = self._db.execute("SELECT data FROM checkpoints WHERE key = ?", (key,)).fetchone()
        return json.loads(row[0]) if row else None

    # -- stats --------------------------------------------------------------
    def stats(self, *, parent_id: str | None = None) -> dict[str, int]:
        clause = " WHERE parent_id = ?" if parent_id is not None else ""
        params = (parent_id,) if parent_id is not None else ()
        with self._lock:
            rows = self._db.execute(
                f"SELECT status, COUNT(*) FROM tasks{clause} GROUP BY status", params
            ).fetchall()
        counts = {status.value: 0 for status in TaskStatus}
        for status, count in rows:
            counts[str(status)] = int(count)
        counts["total"] = sum(counts.values())
        return counts

    def delete(self, task_id: str) -> bool:
        with self._lock, transaction(self._db):
            cursor = self._db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return cursor.rowcount > 0
