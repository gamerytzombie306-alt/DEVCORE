from __future__ import annotations

import unittest

from helpers import TempDirTestCase

from sigma.agents import (
    BASE_PIPELINE,
    ROLES,
    AgentWorkforce,
    Orchestrator,
    Role,
    pipeline_for_objective,
)
from sigma.models.registry import ModelRecord, ModelRegistry
from sigma.models.router import ModelRouter
from sigma.tasks import TaskOutcome, TaskStatus, TaskStore


class WorkforceTests(unittest.TestCase):
    def test_roles_are_distinct_and_complete(self):
        workforce = AgentWorkforce()
        self.assertEqual(len(ROLES), 10)
        self.assertEqual(len(set(workforce.ids())), 10)
        missions = {role.mission for role in workforce.all()}
        self.assertEqual(len(missions), 10)
        for role in workforce.all():
            self.assertTrue(role.acceptance)
            self.assertIn(role.mission, role.system_prompt())

    def test_unknown_role(self):
        with self.assertRaises(KeyError):
            AgentWorkforce().get("wizard")

    def test_duplicate_role_ids_rejected(self):
        role = Role("x", "X", "mission", ("r",), ("o",), ("a",))
        with self.assertRaises(ValueError):
            AgentWorkforce((role, role))

    def test_prompt_for(self):
        messages = AgentWorkforce().prompt_for("reviewer", "review this")
        self.assertEqual(messages[0]["role"], "system")
        self.assertIn("review this", messages[1]["content"])


class PipelineTests(unittest.TestCase):
    def test_base_pipeline_order(self):
        keys = [step.key for step in pipeline_for_objective("write a function")]
        self.assertEqual(keys, [step.key for step in BASE_PIPELINE])
        self.assertIn("security", keys)
        self.assertIn("review", keys)

    def test_data_objective_adds_data_step(self):
        steps = pipeline_for_objective("analyse this dataset and build a report")
        keys = [step.key for step in steps]
        self.assertIn("data_analysis", keys)
        architecture = next(step for step in steps if step.key == "architecture")
        self.assertIn("data_analysis", architecture.depends_on)

    def test_creative_objective_adds_creative_step(self):
        steps = pipeline_for_objective("design the art direction for a game")
        self.assertIn("creative_direction", [step.key for step in steps])


class OrchestratorTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.registry = ModelRegistry(self.tmp / "sigma.sqlite3")
        self.addCleanup(self.registry.close)
        self.registry.upsert(
            ModelRecord(
                id="mock:model", name="Mock", provider="mock", context_window=32768,
                max_output=4096, supports_tools=True, supports_vision=True, status="available",
            )
        )
        self.router = ModelRouter(self.registry)
        self.store = TaskStore(self.tmp / "tasks.sqlite3")
        self.addCleanup(self.store.close)
        self.workforce = AgentWorkforce()

    def passing_runner(self, task, role):
        return TaskOutcome.success(
            verdict="pass" if role.id in {"reviewer", "security"} else "done",
            summary=f"{role.id} ok",
            acceptance_met=list(role.acceptance),
        )

    def orchestrator(self, runner, **kwargs) -> Orchestrator:
        return Orchestrator(
            self.store, self.router, runner, workforce=self.workforce,
            max_workers=2, backoff_base=0.0, **kwargs,
        )

    def test_plan_creates_pipeline_with_dependencies_and_models(self):
        root, steps = self.orchestrator(self.passing_runner).plan("Build a small parser")
        children = self.store.children(root.id)
        self.assertEqual(len(children), len(BASE_PIPELINE))
        self.assertTrue(all(task.parent_id == root.id for task in children))
        self.assertTrue(all(task.assigned_model == "mock:model" for task in children))
        implementation = steps["implementation"]
        architecture = steps["architecture"]
        self.assertIn(architecture.id, self.store.dependencies(implementation.id))
        self.assertEqual(root.role, "orchestrator")

    def test_plan_rejects_empty_objective(self):
        with self.assertRaises(ValueError):
            self.orchestrator(self.passing_runner).plan("   ")

    def test_run_completes(self):
        report = self.orchestrator(self.passing_runner).run("Build a small parser")
        self.assertEqual(report.verdict, "complete")
        self.assertEqual(report.issues, [])
        root = self.store.get(report.root_id)
        self.assertEqual(root.status, TaskStatus.DONE)
        self.assertEqual(report.models, {"mock:model": len(BASE_PIPELINE)})
        self.assertEqual(len(report.runs), 1)

    def test_run_repairs_review_failure(self):
        def runner(task, role):
            if role.id == "reviewer":
                return TaskOutcome.success(verdict="fail", summary="needs work", acceptance_met=list(role.acceptance))
            return TaskOutcome.success(verdict="pass", acceptance_met=list(role.acceptance))

        report = self.orchestrator(runner, max_repair_rounds=1).run("Build a small parser")
        titles = [task["title"] for task in report.tasks]
        self.assertTrue(any(title.startswith("Repair:") for title in titles))
        self.assertIn("Retest after repair", titles)
        self.assertEqual(report.verdict, "complete")  # retest succeeded
        self.assertEqual(report.repair_rounds, 1)

    def test_run_reports_incomplete_when_repair_fails(self):
        def runner(task, role):
            if role.id == "reviewer":
                return TaskOutcome.success(verdict="fail", summary="needs work", acceptance_met=list(role.acceptance))
            if role.id == "debugger":
                return TaskOutcome.failure("cannot repair", retryable=False)
            return TaskOutcome.success(verdict="pass", acceptance_met=list(role.acceptance))

        report = self.orchestrator(runner, max_repair_rounds=1).run("Build a small parser")
        self.assertEqual(report.verdict, "incomplete")
        self.assertTrue(any(issue.role == "reviewer" for issue in report.issues))
        self.assertEqual(self.store.get(report.root_id).status, TaskStatus.FAILED)

    def test_security_block_stops_repair(self):
        def runner(task, role):
            if role.id == "security":
                return TaskOutcome.success(verdict="blocked", summary="unsafe", acceptance_met=list(role.acceptance))
            return TaskOutcome.success(verdict="pass", acceptance_met=list(role.acceptance))

        report = self.orchestrator(runner, max_repair_rounds=2).run("Build a small parser")
        self.assertEqual(report.verdict, "blocked")
        self.assertEqual(report.repair_rounds, 0)
        self.assertEqual(self.store.get(report.root_id).status, TaskStatus.BLOCKED)

    def test_resume_skips_completed_work(self):
        orchestrator = self.orchestrator(self.passing_runner)
        root, steps = orchestrator.plan("Build a small parser")
        for task in steps.values():
            self.store.update(
                task.id, status=TaskStatus.DONE,
                result={"verdict": "pass", "acceptance_met": list(self.workforce.get(task.role).acceptance)},
                finish=True,
            )
        report = orchestrator.run(root_id=root.id)
        self.assertEqual(report.verdict, "complete")
        self.assertEqual(report.runs[0]["executed"], 0)

    def test_resume_recovers_interrupted_task(self):
        orchestrator = self.orchestrator(self.passing_runner)
        root, steps = orchestrator.plan("Build a small parser")
        victim = steps["research"]
        self.store.update(victim.id, status=TaskStatus.RUNNING, increment_attempts=True, start=True)
        report = orchestrator.run(root_id=root.id)
        self.assertEqual(report.verdict, "complete")
        self.assertEqual(self.store.get(victim.id).status, TaskStatus.DONE)

    def test_acceptance_gap_reported(self):
        def runner(task, role):
            return TaskOutcome.success(verdict="pass", acceptance_met=[])

        report = self.orchestrator(runner, max_repair_rounds=0).run("Build a small parser")
        self.assertEqual(report.verdict, "incomplete")
        self.assertTrue(any(issue.kind == "acceptance" for issue in report.issues))


if __name__ == "__main__":
    unittest.main()
