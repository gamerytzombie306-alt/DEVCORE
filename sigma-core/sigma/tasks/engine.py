"""Task execution engine: scheduling, retries, pause/resume/cancel and recovery.

Executors are plain callables, so the engine is model-agnostic: an executor may
call a model, run a tool, or do nothing but echo in a test. All database work
happens on the calling thread; parallel workers only run the executor.
"""

from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from typing import Any, Callable

from ..util import Clock, utc_now
from .store import Task, TaskStatus, TaskStore


@dataclass
class TaskOutcome:
    ok: bool
    result: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    retryable: bool = False

    @classmethod
    def success(cls, **result: Any) -> "TaskOutcome":
        return cls(ok=True, result=result)

    @classmethod
    def failure(cls, error: str, *, retryable: bool = False) -> "TaskOutcome":
        return cls(ok=False, error=error, retryable=retryable)


Executor = Callable[[Task], TaskOutcome]


@dataclass
class RunReport:
    executed: int = 0
    succeeded: int = 0
    failed: int = 0
    retried: int = 0
    blocked: int = 0
    cancelled: int = 0
    skipped: int = 0
    paused: bool = False
    duration_s: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "executed": self.executed,
            "succeeded": self.succeeded,
            "failed": self.failed,
            "retried": self.retried,
            "blocked": self.blocked,
            "cancelled": self.cancelled,
            "skipped": self.skipped,
            "paused": self.paused,
            "duration_s": round(self.duration_s, 3),
        }


class TaskEngine:
    def __init__(
        self,
        store: TaskStore,
        executor: Executor,
        *,
        max_workers: int = 1,
        clock: Clock | None = None,
        backoff_base: float = 0.0,
        checkpoint_key: str = "engine",
    ) -> None:
        if max_workers < 1:
            raise ValueError("max_workers must be >= 1")
        self.store = store
        self.executor = executor
        self.max_workers = max_workers
        self.clock = clock or Clock()
        self.backoff_base = max(0.0, backoff_base)
        self.checkpoint_key = checkpoint_key
        self._pause = threading.Event()
        self._cancel = threading.Event()

    # -- controls -----------------------------------------------------------
    def pause(self) -> None:
        self._pause.set()

    def resume(self) -> None:
        self._pause.clear()

    def cancel(self) -> None:
        self._cancel.set()

    def clear_cancel(self) -> None:
        self._cancel.clear()

    @property
    def paused(self) -> bool:
        return self._pause.is_set()

    @property
    def cancelled(self) -> bool:
        return self._cancel.is_set()

    # -- execution ----------------------------------------------------------
    def run(
        self,
        *,
        parent_id: str | None = None,
        limit: int | None = None,
        until_complete: bool = True,
        recover: bool = True,
    ) -> RunReport:
        started = self.clock.now()
        report = RunReport()
        if recover:
            self.store.recover_interrupted()
        while True:
            if self._cancel.is_set():
                report.cancelled += self.cancel_pending(parent_id)
                break
            if self._pause.is_set():
                report.paused = True
                break
            if limit is not None and report.executed >= limit:
                break
            ready = self.store.ready_tasks(limit=max(self.max_workers, 1), parent_id=parent_id)
            if not ready:
                break
            batch = ready[: self.max_workers] if self.max_workers > 1 else ready[:1]
            self._run_batch(batch, report)
            if not until_complete:
                break
        stats = self.store.stats(parent_id=parent_id)
        report.blocked = stats.get("blocked", 0)
        report.skipped = stats.get("pending", 0)
        report.duration_s = self.clock.now() - started
        self.store.save_checkpoint(
            self.checkpoint_key,
            {"report": report.to_dict(), "stats": stats, "saved_at": utc_now()},
        )
        return report

    def step(self, *, parent_id: str | None = None) -> Task | None:
        ready = self.store.ready_tasks(limit=1, parent_id=parent_id)
        if not ready:
            return None
        task = ready[0]
        report = RunReport()
        self._run_batch([task], report)
        return self.store.get(task.id)

    def cancel_pending(self, parent_id: str | None = None) -> int:
        count = 0
        for task in self.store.list(limit=100000, parent_id=parent_id):
            if task.status in {TaskStatus.PENDING, TaskStatus.READY, TaskStatus.PAUSED}:
                self.store.set_status(task.id, TaskStatus.CANCELLED, error="cancelled by user")
                count += 1
        return count

    def _run_batch(self, batch: list[Task], report: RunReport) -> None:
        running: list[Task] = []
        for task in batch:
            updated = self.store.update(
                task.id,
                status=TaskStatus.RUNNING,
                increment_attempts=True,
                start=True,
            )
            self.store.log_event(task.id, "started", f"attempt {updated.attempts}/{updated.max_attempts}")
            running.append(updated)

        if self.max_workers > 1 and len(running) > 1:
            with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
                futures = {pool.submit(self._invoke, task): task for task in running}
                for future in as_completed(futures):
                    task = futures[future]
                    self._process(task, future.result(), report)
        else:
            for task in running:
                self._process(task, self._invoke(task), report)

    def _invoke(self, task: Task) -> TaskOutcome:
        try:
            outcome = self.executor(task)
        except Exception as exc:  # executor bugs are retryable up to max_attempts
            return TaskOutcome.failure(f"{type(exc).__name__}: {exc}", retryable=True)
        if not isinstance(outcome, TaskOutcome):
            return TaskOutcome.failure(
                f"executor returned {type(outcome).__name__}, expected TaskOutcome", retryable=False
            )
        return outcome

    def _process(self, task: Task, outcome: TaskOutcome, report: RunReport) -> None:
        report.executed += 1
        current = self.store.require(task.id)
        if outcome.ok:
            self.store.update(
                task.id, status=TaskStatus.DONE, result=outcome.result, error="", finish=True
            )
            self.store.log_event(task.id, "done", f"attempt {current.attempts}")
            report.succeeded += 1
        else:
            error = outcome.error or "unknown error"
            if outcome.retryable and current.attempts < current.max_attempts:
                self.store.update(task.id, status=TaskStatus.READY, error=error)
                self.store.log_event(
                    task.id, "retry", f"attempt {current.attempts}/{current.max_attempts}: {error}"
                )
                report.retried += 1
                if self.backoff_base > 0:
                    self.clock.sleep(min(30.0, self.backoff_base * (2 ** (current.attempts - 1))))
            else:
                self.store.set_status(task.id, TaskStatus.FAILED, error=error)
                report.failed += 1
        self.store.save_checkpoint(
            self.checkpoint_key,
            {
                "last_task": task.id,
                "report": report.to_dict(),
                "stats": self.store.stats(),
                "saved_at": utc_now(),
            },
        )
