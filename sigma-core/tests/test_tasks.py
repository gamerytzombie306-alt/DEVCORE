from __future__ import annotations

import unittest

from helpers import TempDirTestCase

from sigma.tasks import TaskEngine, TaskOutcome, TaskStatus, TaskStore
from sigma.util import FakeClock


class StoreTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.store = TaskStore(self.tmp / "tasks.sqlite3")
        self.addCleanup(self.store.close)

    def test_create_get_list(self):
        task = self.store.create_task("Build it", description="details", role="developer", priority=3)
        loaded = self.store.get(task.id)
        self.assertEqual(loaded.title, "Build it")
        self.assertEqual(loaded.status, TaskStatus.PENDING)
        self.assertEqual(loaded.metadata, {})
        self.assertEqual([t.id for t in self.store.list()], [task.id])
        self.assertIsNone(self.store.get("tsk_missing"))

    def test_create_validation(self):
        with self.assertRaises(ValueError):
            self.store.create_task("  ")
        with self.assertRaises(ValueError):
            self.store.create_task("x", max_attempts=0)
        with self.assertRaises(KeyError):
            self.store.create_task("x", parent_id="tsk_missing")

    def test_parent_child(self):
        parent = self.store.create_task("root")
        child = self.store.create_task("child", parent_id=parent.id)
        self.assertEqual([t.id for t in self.store.children(parent.id)], [child.id])
        self.store.delete(parent.id)
        self.assertIsNone(self.store.get(child.id))

    def test_dependencies_and_cycle_detection(self):
        a = self.store.create_task("a")
        b = self.store.create_task("b")
        c = self.store.create_task("c")
        self.store.add_dependency(b.id, a.id)
        self.store.add_dependency(c.id, b.id)
        self.assertEqual(self.store.dependencies(c.id), [b.id])
        self.assertEqual(self.store.dependents(a.id), [b.id])
        with self.assertRaises(ValueError):
            self.store.add_dependency(a.id, c.id)
        with self.assertRaises(ValueError):
            self.store.add_dependency(a.id, a.id)
        graph = self.store.dependency_graph(c.id)
        self.assertEqual(set(graph), {a.id, b.id, c.id})

    def test_readiness_and_blocking(self):
        a = self.store.create_task("a")
        b = self.store.create_task("b")
        c = self.store.create_task("c")
        self.store.add_dependency(b.id, a.id)
        self.store.add_dependency(c.id, a.id)
        ready = self.store.ready_tasks()
        self.assertEqual([t.id for t in ready], [a.id])
        self.store.set_status(a.id, TaskStatus.DONE)
        ready_ids = {t.id for t in self.store.ready_tasks()}
        self.assertEqual(ready_ids, {b.id, c.id})
        self.store.set_status(b.id, TaskStatus.FAILED)
        c_status = self.store.get(c.id).status
        self.assertEqual(c_status, TaskStatus.READY)
        d = self.store.create_task("d")
        self.store.add_dependency(d.id, b.id)
        self.store.refresh_readiness()
        self.assertEqual(self.store.get(d.id).status, TaskStatus.BLOCKED)

    def test_recover_interrupted(self):
        retry = self.store.create_task("retry", max_attempts=3)
        self.store.update(retry.id, status=TaskStatus.RUNNING, increment_attempts=True, start=True)
        self.assertEqual(self.store.recover_interrupted(), [retry.id])
        recovered = self.store.get(retry.id)
        self.assertEqual(recovered.status, TaskStatus.READY)
        self.assertEqual(recovered.attempts, 2)

        exhausted = self.store.create_task("exhausted", max_attempts=1)
        self.store.update(exhausted.id, status=TaskStatus.RUNNING, increment_attempts=True, start=True)
        self.store.recover_interrupted()
        final = self.store.get(exhausted.id)
        self.assertEqual(final.status, TaskStatus.FAILED)
        self.assertIn("attempts exhausted", final.error)

    def test_events_and_checkpoint(self):
        task = self.store.create_task("a")
        self.store.log_event(task.id, "note", "hello")
        events = self.store.events(task.id)
        self.assertEqual(events[0]["event"], "note")
        self.assertGreaterEqual(len(events), 2)  # created + note
        self.store.save_checkpoint("engine", {"step": 2})
        self.assertEqual(self.store.checkpoint("engine"), {"step": 2})
        self.store.save_checkpoint("engine", {"step": 3})
        self.assertEqual(self.store.checkpoint("engine"), {"step": 3})
        self.assertIsNone(self.store.checkpoint("missing"))

    def test_stats(self):
        a = self.store.create_task("a")
        self.store.create_task("b")
        self.store.set_status(a.id, TaskStatus.DONE)
        stats = self.store.stats()
        self.assertEqual(stats["done"], 1)
        self.assertEqual(stats["pending"], 1)
        self.assertEqual(stats["total"], 2)


class EngineTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.store = TaskStore(self.tmp / "tasks.sqlite3")
        self.addCleanup(self.store.close)
        self.clock = FakeClock()

    def engine(self, executor, **kwargs) -> TaskEngine:
        return TaskEngine(self.store, executor, clock=self.clock, **kwargs)

    def test_chain_success(self):
        a = self.store.create_task("a")
        b = self.store.create_task("b")
        self.store.add_dependency(b.id, a.id)
        seen = []

        def executor(task):
            seen.append(task.title)
            return TaskOutcome.success(output=task.title)

        report = self.engine(executor).run()
        self.assertEqual(seen, ["a", "b"])
        self.assertEqual(report.succeeded, 2)
        self.assertEqual(report.failed, 0)
        self.assertEqual(self.store.get(a.id).status, TaskStatus.DONE)
        self.assertEqual(self.store.get(b.id).result, {"output": "b"})
        self.assertIsNotNone(self.store.checkpoint("engine"))

    def test_retry_then_success(self):
        self.store.create_task("flaky", max_attempts=2)
        calls = {"n": 0}

        def executor(task):
            calls["n"] += 1
            if calls["n"] == 1:
                return TaskOutcome.failure("transient", retryable=True)
            return TaskOutcome.success()

        report = self.engine(executor, backoff_base=1.0).run()
        self.assertEqual(report.retried, 1)
        self.assertEqual(report.succeeded, 1)
        self.assertEqual(calls["n"], 2)
        self.assertEqual(self.clock.slept, [1.0])

    def test_permanent_failure_blocks_dependent(self):
        a = self.store.create_task("a")
        b = self.store.create_task("b")
        self.store.add_dependency(b.id, a.id)

        report = self.engine(lambda task: TaskOutcome.failure("broken", retryable=False)).run()
        self.assertEqual(report.failed, 1)
        self.assertEqual(self.store.get(a.id).status, TaskStatus.FAILED)
        self.assertEqual(self.store.get(b.id).status, TaskStatus.BLOCKED)
        self.assertEqual(report.blocked, 1)

    def test_executor_exception_is_retryable(self):
        self.store.create_task("boom", max_attempts=2)

        def executor(task):
            raise RuntimeError("kaboom")

        report = self.engine(executor).run()
        self.assertEqual(report.failed, 1)
        self.assertIn("kaboom", self.store.list()[0].error)

    def test_pause_and_resume(self):
        self.store.create_task("a")
        self.store.create_task("b")
        holder = {}

        def executor(task):
            holder["engine"].pause()
            return TaskOutcome.success()

        engine = self.engine(executor)
        holder["engine"] = engine
        report = engine.run()
        self.assertTrue(report.paused)
        self.assertEqual(report.executed, 1)
        engine.resume()
        report = engine.run()
        self.assertEqual(report.succeeded, 1)
        self.assertEqual(self.store.stats()["done"], 2)

    def test_cancel_stops_and_cancels_pending(self):
        self.store.create_task("a")
        self.store.create_task("b")
        holder = {}

        def executor(task):
            holder["engine"].cancel()
            return TaskOutcome.success()

        engine = self.engine(executor)
        holder["engine"] = engine
        report = engine.run()
        self.assertEqual(report.cancelled, 1)
        statuses = sorted(task.status.value for task in self.store.list())
        self.assertEqual(statuses, ["cancelled", "done"])

    def test_persistence_and_resume_after_reopen(self):
        self.store.create_task("a")
        self.store.create_task("b")
        executor = lambda task: TaskOutcome.success()  # noqa: E731
        first = self.engine(executor).run(limit=1)
        self.assertEqual(first.succeeded, 1)
        self.store.close()

        reopened = TaskStore(self.tmp / "tasks.sqlite3")
        self.addCleanup(reopened.close)
        engine = TaskEngine(reopened, executor, clock=self.clock)
        second = engine.run()
        self.assertEqual(second.succeeded, 1)
        self.assertEqual(reopened.stats()["done"], 2)

    def test_interrupted_task_recovered_on_next_run(self):
        task = self.store.create_task("crashed", max_attempts=2)
        self.store.update(task.id, status=TaskStatus.RUNNING, increment_attempts=True, start=True)
        report = self.engine(lambda t: TaskOutcome.success()).run()
        self.assertEqual(report.succeeded, 1)
        self.assertEqual(self.store.get(task.id).status, TaskStatus.DONE)

    def test_parallel_workers(self):
        for index in range(4):
            self.store.create_task(f"t{index}")
        report = self.engine(lambda task: TaskOutcome.success(), max_workers=2).run()
        self.assertEqual(report.succeeded, 4)

    def test_step_runs_exactly_one(self):
        self.store.create_task("a")
        self.store.create_task("b")
        engine = self.engine(lambda task: TaskOutcome.success())
        task = engine.step()
        self.assertIsNotNone(task)
        self.assertEqual(task.status, TaskStatus.DONE)
        self.assertEqual(self.store.stats()["done"], 1)
        self.assertEqual(self.store.stats()["ready"], 1)


if __name__ == "__main__":
    unittest.main()
