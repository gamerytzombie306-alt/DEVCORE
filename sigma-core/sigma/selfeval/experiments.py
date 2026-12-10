"""Measured self-improvement: controlled experiments with keep/revert decisions.

This improves the *orchestration system* (prompts, routing, workflows, skills),
not the underlying model. Decisions require a minimum sample size and a minimum
effect; security-related changes can never be applied automatically.
"""

from __future__ import annotations

import json
import shutil
import sqlite3
import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

from ..db import connect, migrate
from ..util import new_id, sha256_file, utc_now

MIGRATIONS = [
    """
    CREATE TABLE experiments (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        hypothesis TEXT NOT NULL,
        change TEXT NOT NULL,
        baseline TEXT NOT NULL DEFAULT '{}',
        candidate TEXT NOT NULL DEFAULT '{}',
        metric TEXT NOT NULL DEFAULT '',
        direction TEXT NOT NULL DEFAULT 'higher',
        min_delta REAL NOT NULL DEFAULT 0.0,
        min_samples INTEGER NOT NULL DEFAULT 1,
        decision TEXT NOT NULL DEFAULT 'pending',
        delta REAL,
        reason TEXT NOT NULL DEFAULT '',
        security_related INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL,
        decided_at TEXT
    );
    CREATE TABLE config_snapshots (
        id TEXT PRIMARY KEY,
        directory TEXT NOT NULL,
        manifest TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    """
]

DECISIONS = ("pending", "keep", "revert", "inconclusive")


@dataclass
class Experiment:
    id: str
    name: str
    hypothesis: str
    change: str
    baseline: dict[str, Any]
    candidate: dict[str, Any]
    metric: str = ""
    direction: str = "higher"
    min_delta: float = 0.0
    min_samples: int = 1
    decision: str = "pending"
    delta: float | None = None
    reason: str = ""
    security_related: bool = False
    created_at: str = ""
    decided_at: str | None = None

    @property
    def apply_allowed(self) -> bool:
        """A kept experiment may be applied only if it is not security-related."""
        return self.decision == "keep" and not self.security_related

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "hypothesis": self.hypothesis,
            "change": self.change,
            "metric": self.metric,
            "direction": self.direction,
            "decision": self.decision,
            "delta": self.delta,
            "reason": self.reason,
            "security_related": self.security_related,
            "apply_allowed": self.apply_allowed,
            "created_at": self.created_at,
            "decided_at": self.decided_at,
        }


def _samples(value: Any) -> list[float]:
    if isinstance(value, (int, float)):
        return [float(value)]
    if isinstance(value, Sequence):
        return [float(item) for item in value]
    raise TypeError(f"metric values must be numbers or sequences, got {type(value).__name__}")


def evaluate(
    baseline: dict[str, Any],
    candidate: dict[str, Any],
    metric: str,
    *,
    direction: str = "higher",
    min_delta: float = 0.0,
    min_samples: int = 1,
) -> dict[str, Any]:
    """Decide keep/revert/inconclusive from measured samples of one metric."""
    if direction not in {"higher", "lower"}:
        raise ValueError("direction must be 'higher' or 'lower'")
    if min_samples < 1:
        raise ValueError("min_samples must be >= 1")
    if metric not in baseline or metric not in candidate:
        raise KeyError(f"metric {metric!r} missing from one of the measurements")
    base = _samples(baseline[metric])
    cand = _samples(candidate[metric])
    if len(base) < min_samples or len(cand) < min_samples:
        return {
            "decision": "inconclusive",
            "reason": f"insufficient samples (need {min_samples}, got {len(base)}/{len(cand)})",
            "delta": None,
        }
    mean_base = statistics.fmean(base)
    mean_cand = statistics.fmean(cand)
    delta = mean_cand - mean_base
    improvement = delta if direction == "higher" else -delta
    if improvement > min_delta:
        decision = "keep"
        reason = f"improved {metric} by {improvement:.4f} (> {min_delta})"
    elif improvement < -min_delta:
        decision = "revert"
        reason = f"regressed {metric} by {improvement:.4f} (< -{min_delta})"
    else:
        decision = "inconclusive"
        reason = f"effect {improvement:.4f} within +/-{min_delta}"
    return {
        "decision": decision,
        "reason": reason,
        "delta": round(delta, 6),
        "baseline_mean": round(mean_base, 6),
        "candidate_mean": round(mean_cand, 6),
        "n_baseline": len(base),
        "n_candidate": len(cand),
    }


class ExperimentStore:
    def __init__(self, db_path: str | Path) -> None:
        self._db: sqlite3.Connection = connect(Path(db_path))
        migrate(self._db, MIGRATIONS, component="experiments")

    def close(self) -> None:
        self._db.close()

    def create(
        self,
        name: str,
        hypothesis: str,
        change: str,
        *,
        baseline: dict[str, Any] | None = None,
        candidate: dict[str, Any] | None = None,
        security_related: bool = False,
    ) -> Experiment:
        if not name.strip() or not hypothesis.strip():
            raise ValueError("experiment needs a name and a hypothesis")
        experiment_id = new_id("exp")
        self._db.execute(
            """INSERT INTO experiments (id, name, hypothesis, change, baseline, candidate,
               security_related, created_at) VALUES (?,?,?,?,?,?,?,?)""",
            (
                experiment_id, name.strip(), hypothesis.strip(), change,
                json.dumps(baseline or {}), json.dumps(candidate or {}),
                int(security_related), utc_now(),
            ),
        )
        self._db.commit()
        return self.get(experiment_id)  # type: ignore[return-value]

    def get(self, experiment_id: str) -> Experiment | None:
        row = self._db.execute("SELECT * FROM experiments WHERE id = ?", (experiment_id,)).fetchone()
        return _row(row) if row else None

    def list(self, *, decision: str | None = None) -> list[Experiment]:
        if decision is not None and decision not in DECISIONS:
            raise ValueError(f"invalid decision {decision!r}")
        if decision:
            rows = self._db.execute(
                "SELECT * FROM experiments WHERE decision = ? ORDER BY created_at DESC", (decision,)
            ).fetchall()
        else:
            rows = self._db.execute("SELECT * FROM experiments ORDER BY created_at DESC").fetchall()
        return [_row(row) for row in rows]

    def decide(
        self,
        experiment_id: str,
        *,
        baseline: dict[str, Any] | None = None,
        candidate: dict[str, Any] | None = None,
        metric: str | None = None,
        direction: str | None = None,
        min_delta: float | None = None,
        min_samples: int | None = None,
    ) -> Experiment:
        experiment = self.get(experiment_id)
        if experiment is None:
            raise KeyError(f"unknown experiment: {experiment_id}")
        base = baseline if baseline is not None else experiment.baseline
        cand = candidate if candidate is not None else experiment.candidate
        chosen_metric = metric or experiment.metric
        if not chosen_metric:
            raise ValueError("a metric is required to decide an experiment")
        outcome = evaluate(
            base,
            cand,
            chosen_metric,
            direction=direction or experiment.direction,
            min_delta=experiment.min_delta if min_delta is None else min_delta,
            min_samples=experiment.min_samples if min_samples is None else min_samples,
        )
        self._db.execute(
            """UPDATE experiments SET baseline = ?, candidate = ?, metric = ?, direction = ?,
               min_delta = ?, min_samples = ?, decision = ?, delta = ?, reason = ?, decided_at = ?
               WHERE id = ?""",
            (
                json.dumps(base), json.dumps(cand), chosen_metric, direction or experiment.direction,
                experiment.min_delta if min_delta is None else min_delta,
                experiment.min_samples if min_samples is None else min_samples,
                outcome["decision"], outcome.get("delta"), outcome["reason"], utc_now(), experiment_id,
            ),
        )
        self._db.commit()
        return self.get(experiment_id)  # type: ignore[return-value]

    # -- configuration snapshots / rollback --------------------------------
    def snapshot(self, paths: Sequence[str | Path], directory: str | Path) -> dict[str, Any]:
        snapshot_id = new_id("snap")
        target = Path(directory) / snapshot_id
        target.mkdir(parents=True, exist_ok=True)
        manifest: list[dict[str, str]] = []
        for index, item in enumerate(paths):
            source = Path(item).expanduser().resolve()
            if not source.is_file():
                raise FileNotFoundError(f"cannot snapshot missing file: {source}")
            stored = target / f"{index:03d}_{source.name}"
            shutil.copy2(source, stored)
            manifest.append({"source": str(source), "stored": str(stored), "sha256": sha256_file(source)})
        self._db.execute(
            "INSERT INTO config_snapshots (id, directory, manifest, created_at) VALUES (?,?,?,?)",
            (snapshot_id, str(target), json.dumps(manifest), utc_now()),
        )
        self._db.commit()
        return {"id": snapshot_id, "directory": str(target), "files": [item["source"] for item in manifest]}

    def get_snapshot(self, snapshot_id: str) -> dict[str, Any] | None:
        row = self._db.execute("SELECT * FROM config_snapshots WHERE id = ?", (snapshot_id,)).fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "directory": row["directory"],
            "manifest": json.loads(row["manifest"]),
            "created_at": row["created_at"],
        }

    def rollback(self, snapshot_id: str, *, confirm: bool = False) -> list[str]:
        """Restore snapshotted files. Refuses without explicit confirmation."""
        if not confirm:
            raise PermissionError("rollback modifies files; pass confirm=True after reviewing the snapshot")
        snapshot = self.get_snapshot(snapshot_id)
        if snapshot is None:
            raise KeyError(f"unknown snapshot: {snapshot_id}")
        restored: list[str] = []
        for item in snapshot["manifest"]:
            source = Path(item["stored"])
            target = Path(item["source"])
            if not source.is_file():
                raise FileNotFoundError(f"snapshot is incomplete: {source}")
            if target.is_file() and sha256_file(target) != item["sha256"]:
                backup = target.with_suffix(target.suffix + ".pre-rollback")
                shutil.copy2(target, backup)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            restored.append(str(target))
        return restored


def _row(row: sqlite3.Row) -> Experiment:
    data = dict(row)
    data["baseline"] = json.loads(data["baseline"] or "{}")
    data["candidate"] = json.loads(data["candidate"] or "{}")
    data["security_related"] = bool(data["security_related"])
    return Experiment(**data)
