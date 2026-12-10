"""SQLite connection and migration helpers.

Every persistent component owns its tables in a SQLite file. WAL mode keeps
reads fast while an orchestrator writes, and ``user_version`` gives each store
a simple, explicit schema version.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


def connect(path: str | Path) -> sqlite3.Connection:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(
        str(target), timeout=30.0, check_same_thread=False, isolation_level=None
    )
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA journal_mode=WAL")
    connection.execute("PRAGMA foreign_keys=ON")
    connection.execute("PRAGMA busy_timeout=30000")
    connection.execute("PRAGMA synchronous=NORMAL")
    return connection


@contextmanager
def transaction(connection: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    try:
        connection.execute("BEGIN IMMEDIATE")
        yield connection
        connection.execute("COMMIT")
    except BaseException:
        connection.execute("ROLLBACK")
        raise


def migrate(connection: sqlite3.Connection, migrations: list[str], *, component: str = "default") -> int:
    """Apply a component's migrations, tracking its version in a table.

    Several stores may share one database file, so versions are tracked per
    component instead of in SQLite's single ``user_version`` pragma.
    ``executescript`` commits any open transaction, so each migration and its
    version bump are wrapped in the script itself to stay atomic.
    """
    if not component or not component.replace("_", "").isalnum() or not component.islower():
        raise ValueError(f"invalid migration component: {component!r}")
    connection.execute(
        "CREATE TABLE IF NOT EXISTS schema_migrations (component TEXT PRIMARY KEY, version INTEGER NOT NULL)"
    )
    row = connection.execute(
        "SELECT version FROM schema_migrations WHERE component = ?", (component,)
    ).fetchone()
    current = int(row[0]) if row else 0
    if current > len(migrations):
        raise RuntimeError(
            f"database schema for {component!r} is version {current}, newer than this build"
        )
    for index in range(current, len(migrations)):
        script = migrations[index]
        try:
            connection.executescript(
                "BEGIN IMMEDIATE;\n"
                f"{script}\n"
                f"INSERT OR REPLACE INTO schema_migrations (component, version) VALUES ('{component}', {index + 1});\n"
                "COMMIT;"
            )
        except sqlite3.Error:
            try:
                connection.execute("ROLLBACK")
            except sqlite3.OperationalError:
                pass
            raise
    return len(migrations)
