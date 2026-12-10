"""Persistent provider health tracking and daily quota accounting."""

from __future__ import annotations

import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from ..db import connect, migrate

MIGRATIONS = [
    """
    CREATE TABLE model_health (
        model_id TEXT PRIMARY KEY,
        successes INTEGER NOT NULL DEFAULT 0,
        failures INTEGER NOT NULL DEFAULT 0,
        consecutive_failures INTEGER NOT NULL DEFAULT 0,
        ewma_latency_ms REAL,
        last_error TEXT NOT NULL DEFAULT '',
        last_used_at REAL,
        cooldown_until REAL NOT NULL DEFAULT 0
    );
    CREATE TABLE quota (
        provider TEXT NOT NULL,
        day TEXT NOT NULL,
        tokens_used INTEGER NOT NULL DEFAULT 0,
        cost_used REAL NOT NULL DEFAULT 0,
        PRIMARY KEY (provider, day)
    );
    """
]


def _today() -> str:
    return datetime.now(timezone.utc).date().isoformat()


class HealthMonitor:
    """Circuit-breaker style health scores with a cooldown after repeated failures."""

    def __init__(
        self,
        db_path: str | Path,
        *,
        clock: Callable[[], float] = time.time,
        failure_threshold: int = 3,
        cooldown_s: float = 120.0,
    ) -> None:
        self._db: sqlite3.Connection = connect(Path(db_path))
        migrate(self._db, MIGRATIONS, component="health_quota")
        self._clock = clock
        self.failure_threshold = failure_threshold
        self.cooldown_s = cooldown_s

    def close(self) -> None:
        self._db.close()

    def _ensure(self, model_id: str) -> sqlite3.Row:
        self._db.execute("INSERT OR IGNORE INTO model_health (model_id) VALUES (?)", (model_id,))
        self._db.commit()
        return self._db.execute("SELECT * FROM model_health WHERE model_id = ?", (model_id,)).fetchone()

    def record_success(self, model_id: str, latency_ms: int | None = None) -> None:
        row = self._ensure(model_id)
        ewma = row["ewma_latency_ms"]
        if latency_ms is not None:
            ewma = float(latency_ms) if ewma is None else 0.7 * float(ewma) + 0.3 * float(latency_ms)
        self._db.execute(
            """UPDATE model_health SET successes = successes + 1, consecutive_failures = 0,
               ewma_latency_ms = ?, last_used_at = ?, cooldown_until = 0 WHERE model_id = ?""",
            (ewma, self._clock(), model_id),
        )
        self._db.commit()

    def record_failure(self, model_id: str, error: str = "") -> None:
        row = self._ensure(model_id)
        consecutive = int(row["consecutive_failures"]) + 1
        cooldown_until = row["cooldown_until"]
        if consecutive >= self.failure_threshold:
            cooldown_until = self._clock() + self.cooldown_s
        self._db.execute(
            """UPDATE model_health SET failures = failures + 1, consecutive_failures = ?,
               last_error = ?, last_used_at = ?, cooldown_until = ? WHERE model_id = ?""",
            (consecutive, error[:1000], self._clock(), cooldown_until, model_id),
        )
        self._db.commit()

    def in_cooldown(self, model_id: str) -> bool:
        row = self._db.execute("SELECT cooldown_until FROM model_health WHERE model_id = ?", (model_id,)).fetchone()
        return bool(row and float(row["cooldown_until"]) > self._clock())

    def score(self, model_id: str) -> float:
        """0..1 reliability score (Beta(2,2)-smoothed success rate, 0 in cooldown)."""
        if self.in_cooldown(model_id):
            return 0.0
        row = self._db.execute("SELECT * FROM model_health WHERE model_id = ?", (model_id,)).fetchone()
        if row is None:
            return 0.5  # unknown model: neutral prior
        successes, failures = int(row["successes"]), int(row["failures"])
        return (successes + 2) / (successes + failures + 4)

    def snapshot(self, model_id: str) -> dict:
        row = self._db.execute("SELECT * FROM model_health WHERE model_id = ?", (model_id,)).fetchone()
        data = dict(row) if row else {"model_id": model_id, "successes": 0, "failures": 0}
        data["score"] = self.score(model_id)
        data["in_cooldown"] = self.in_cooldown(model_id)
        return data

    def reset(self, model_id: str) -> None:
        self._db.execute("DELETE FROM model_health WHERE model_id = ?", (model_id,))
        self._db.commit()


class QuotaTracker:
    """Per-provider daily token/cost budget, persisted by UTC day."""

    def __init__(self, db_path: str | Path, *, clock: Callable[[], float] = time.time) -> None:
        self._db: sqlite3.Connection = connect(Path(db_path))
        migrate(self._db, MIGRATIONS, component="health_quota")
        self._clock = clock

    def close(self) -> None:
        self._db.close()

    def usage(self, provider: str, day: str | None = None) -> dict:
        day = day or _today()
        row = self._db.execute(
            "SELECT tokens_used, cost_used FROM quota WHERE provider = ? AND day = ?", (provider, day)
        ).fetchone()
        return {"provider": provider, "day": day, "tokens_used": int(row[0]) if row else 0, "cost_used": float(row[1]) if row else 0.0}

    def can_spend(self, provider: str, tokens: int, budget: int | None, cost: float = 0.0) -> bool:
        if budget is None:
            return True
        used = self.usage(provider)["tokens_used"]
        return used + max(0, tokens) <= budget

    def record(self, provider: str, tokens: int, cost: float = 0.0) -> None:
        self._db.execute(
            """INSERT INTO quota (provider, day, tokens_used, cost_used) VALUES (?,?,?,?)
               ON CONFLICT(provider, day) DO UPDATE SET
                 tokens_used = tokens_used + excluded.tokens_used,
                 cost_used = cost_used + excluded.cost_used""",
            (provider, _today(), max(0, int(tokens)), max(0.0, float(cost))),
        )
        self._db.commit()

    def reset(self, provider: str, day: str | None = None) -> None:
        day = day or _today()
        self._db.execute("DELETE FROM quota WHERE provider = ? AND day = ?", (provider, day))
        self._db.commit()
