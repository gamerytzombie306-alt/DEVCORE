"""Master orchestrator: plans an objective into a specialist pipeline, routes
models per role, executes the durable task graph and checks the outcome.

The planner is deterministic by design (explainable, testable, no model call).
It is an interface: an LLM planner can be plugged in later without changing the
engine or the persistence layer.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Callable, Protocol

from ..models.registry import ModelRegistry
from ..models.router import ModelRouter, TaskProfile, estimate_complexity
from ..tasks.engine import RunReport, TaskEngine, TaskOutcome
from ..tasks.store import Task, TaskStatus, TaskStore
from ..util import Clock
from .roles import AgentWorkforce, Role


@dataclass(frozen=True)
class PipelineStep:
    key: str
    title: str
    role: str
    depends_on: tuple[str, ...] = ()
    complexity: int = 3
    needs_tools: bool = True
    needs_vision: bool = False
    required: bool = True


BASE_PIPELINE: tuple[PipelineStep, ...] = (
    PipelineStep("research", "Research the problem, constraints and existing solutions", "researcher", (), 3),
    PipelineStep("architecture", "Design the solution architecture", "architect", ("research",), 4, False),
    PipelineStep("implementation", "Implement the deliverable", "developer", ("architecture",), 4),
    PipelineStep("testing", "Test the implementation against acceptance criteria", "qa", ("implementation",), 4),
    PipelineStep("review", "Independently review the result and evidence", "reviewer", ("testing",), 4, False),
    PipelineStep("security", "Audit security, permissions and untrusted input", "security", ("implementation",), 4),
    PipelineStep("documentation", "Document usage, recovery and limitations", "documentation", ("review",), 2, False),
)


def pipeline_for_objective(objective: str) -> list[PipelineStep]:
    """Base pipeline plus role-specific steps inferred from the objective."""
    text = (objective or "").lower()
    extras: list[PipelineStep] = []
    if any(marker in text for marker in ("data", "dataset", "csv", "statistic", "analysis", "experiment")):
        extras.append(
            PipelineStep("data_analysis", "Analyse the data and report uncertainty", "data-scientist", ("research",), 4, False)
        )
    if any(marker in text for marker in ("game", "art", "visual", " ui", "concept", "design")):
        extras.append(
            PipelineStep("creative_direction", "Develop the creative direction", "creative", ("research",), 3, False, True)
        )
    steps = list(BASE_PIPELINE)
    if not extras:
        return steps
    result: list[PipelineStep] = []
    extra_keys = tuple(step.key for step in extras)
    for step in steps:
        if step.key == "architecture":
            result.extend(extras)
            result.append(replace(step, depends_on=step.depends_on + extra_keys))
        else:
            result.append(step)
    return result


class Planner(Protocol):
    def __call__(self, objective: str) -> list[PipelineStep]:
        ...


AgentRunner = Callable[[Task, Role], TaskOutcome]


@dataclass
class Issue:
    task_id: str
    role: str
    kind: str
    detail: str
    blocking: bool = True

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "role": self.role,
            "kind": self.kind,
            "detail": self.detail,
            "blocking": self.blocking,
        }


@dataclass
class OrchestrationReport:
    root_id: str
    objective: str
    verdict: str  # complete | incomplete | blocked
    runs: list[dict] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)
    tasks: list[dict] = field(default_factory=list)
    models: dict[str, int] = field(default_factory=dict)
    repair_rounds: int = 0

    def to_dict(self) -> dict:
        return {
            "root_id": self.root_id,
            "objective": self.objective,
            "verdict": self.verdict,
            "repair_rounds": self.repair_rounds,
            "runs": self.runs,
            "issues": [issue.to_dict() for issue in self.issues],
            "models": self.models,
            "tasks": self.tasks,
        }


class Orchestrator:
    def __init__(
        self,
        store: TaskStore,
        router: ModelRouter,
        runner: AgentRunner,
        *,
        workforce: AgentWorkforce | None = None,
        planner: Planner | None = None,
        clock: Clock | None = None,
        max_workers: int = 1,
        backoff_base: float = 0.0,
        max_repair_rounds: int = 1,
    ) -> None:
        self.store = store
        self.router = router
        self.runner = runner
        self.workforce = workforce or AgentWorkforce()
        self.planner: Planner = planner or pipeline_for_objective
        self.clock = clock
        self.max_workers = max_workers
        self.backoff_base = backoff_base
        self.max_repair_rounds = max_repair_rounds

    # -- planning -----------------------------------------------------------
    def plan(self, objective: str, *, parent_id: str | None = None) -> tuple[Task, dict[str, Task]]:
        if not objective.strip():
            raise ValueError("objective must not be empty")
        root = self.store.create_task(
            objective.strip()[:300],
            description=objective,
            role="orchestrator",
            priority=10,
            max_attempts=1,
            parent_id=parent_id,
            metadata={"kind": "orchestration_root", "objective": objective},
        )
        steps = self.planner(objective)
        by_key: dict[str, Task] = {}
        for step in steps:
            role = self.workforce.get(step.role)
            profile = TaskProfile(
                complexity=max(step.complexity, estimate_complexity(objective)),
                needs_tools=step.needs_tools,
                needs_vision=step.needs_vision,
                estimated_input_tokens=1200 + 8 * len(objective),
                expected_output_tokens=1200,
            )
            model = self.router.select(profile)
            task = self.store.create_task(
                step.title,
                description=objective,
                role=step.role,
                parent_id=root.id,
                priority=5 if step.required else 1,
                max_attempts=2,
                assigned_model=model.id if model else None,
                metadata={
                    "step_key": step.key,
                    "required": step.required,
                    "acceptance": list(role.acceptance),
                    "objective": objective,
                },
            )
            by_key[step.key] = task
            for dependency in step.depends_on:
                if dependency not in by_key:
                    raise ValueError(f"pipeline step {step.key!r} depends on unknown step {dependency!r}")
                self.store.add_dependency(task.id, by_key[dependency].id)
        return root, by_key

    # -- execution ----------------------------------------------------------
    def _execute(self, task: Task) -> TaskOutcome:
        role = self.workforce.get(task.role)
        self.store.log_event(task.id, "agent", f"{role.name} using model {task.assigned_model or 'runner-default'}")
        outcome = self.runner(task, role)
        if outcome.ok:
            result = dict(outcome.result or {})
            result.setdefault("role", role.id)
            result.setdefault("model", task.assigned_model or "runner-default")
            return TaskOutcome(ok=True, result=result, error=outcome.error)
        return outcome

    def _engine(self) -> TaskEngine:
        return TaskEngine(
            self.store,
            self._execute,
            max_workers=self.max_workers,
            clock=self.clock,
            backoff_base=self.backoff_base,
        )

    def _issues(self, children: list[Task]) -> list[Issue]:
        issues: list[Issue] = []
        for task in children:
            if task.status == TaskStatus.FAILED:
                issues.append(Issue(task.id, task.role, "failed", task.error or "task failed"))
                continue
            if task.status in {TaskStatus.CANCELLED, TaskStatus.BLOCKED}:
                issues.append(Issue(task.id, task.role, task.status.value, "task did not complete"))
                continue
            if task.status == TaskStatus.DONE and task.result:
                verdict = str(task.result.get("verdict", "")).strip().lower()
                if verdict in {"fail", "failed", "reject", "rejected"}:
                    issues.append(
                        Issue(task.id, task.role, "verdict", str(task.result.get("summary") or verdict))
                    )
                elif verdict == "blocked":
                    issues.append(
                        Issue(task.id, task.role, "blocked", str(task.result.get("summary") or "blocked"), blocking=True)
                    )
                missing = [
                    item for item in (task.metadata.get("acceptance") or [])
                    if item not in (task.result.get("acceptance_met") or [])
                ]
                if missing:
                    issues.append(
                        Issue(task.id, task.role, "acceptance", "unmet acceptance criteria: " + "; ".join(missing))
                    )
        return issues

    def _children(self, root_id: str) -> list[Task]:
        return self.store.children(root_id)

    def run(
        self,
        objective: str | None = None,
        *,
        root_id: str | None = None,
        until_complete: bool = True,
    ) -> OrchestrationReport:
        if root_id is not None:
            root = self.store.require(root_id)
            objective = root.description or root.title
        elif objective is not None:
            root, _ = self.plan(objective)
        else:
            raise ValueError("provide an objective or a root_id")

        runs: list[dict] = []
        engine = self._engine()
        report = engine.run(parent_id=root.id, until_complete=until_complete)
        runs.append(report.to_dict())
        resolved: set[str] = set()
        issues = self._issues(self._children(root.id))

        rounds = 0
        while issues and rounds < self.max_repair_rounds and until_complete:
            if any(issue.kind == "blocked" for issue in issues):
                break
            rounds += 1
            blocking = [issue for issue in issues if issue.blocking]
            if not blocking:
                break
            failed_ids = [issue.task_id for issue in blocking]
            repair = self.store.create_task(
                f"Repair: {blocking[0].detail[:160]}",
                description=f"Objective: {objective}\nIssues:\n" + "\n".join(
                    f"- [{issue.kind}] {issue.role}: {issue.detail} ({issue.task_id})" for issue in blocking
                ),
                role="debugger",
                parent_id=root.id,
                priority=8,
                max_attempts=2,
                metadata={"kind": "repair", "objective": objective, "acceptance": list(self.workforce.get("debugger").acceptance)},
            )
            retest = self.store.create_task(
                "Retest after repair",
                description=f"Objective: {objective}\nRe-run the checks that failed during repair.",
                role="qa",
                parent_id=root.id,
                priority=8,
                max_attempts=2,
                metadata={"kind": "retest", "objective": objective, "acceptance": list(self.workforce.get("qa").acceptance)},
            )
            self.store.add_dependency(retest.id, repair.id)
            runs.append(engine.run(parent_id=root.id, until_complete=True).to_dict())
            repair_after = self.store.require(repair.id)
            retest_after = self.store.require(retest.id)
            if repair_after.status == TaskStatus.DONE and retest_after.status == TaskStatus.DONE:
                # The retest is the evidence that the reported issues were addressed.
                resolved.update(failed_ids)
            issues = [issue for issue in self._issues(self._children(root.id)) if issue.task_id not in resolved]

        children = self._children(root.id)
        blocked = any(
            issue.role == "security" and issue.kind in {"blocked", "verdict"}
            for issue in issues
        )
        if blocked:
            verdict = "blocked"
        elif issues:
            verdict = "incomplete"
        else:
            verdict = "complete"
        if verdict == "complete":
            self.store.set_status(root.id, TaskStatus.DONE)
        elif verdict == "blocked":
            self.store.set_status(root.id, TaskStatus.BLOCKED, error="security block or blocked dependency")
        else:
            self.store.set_status(root.id, TaskStatus.FAILED, error=f"{len(issues)} unresolved issue(s)")

        models: dict[str, int] = {}
        for task in children:
            if task.assigned_model:
                models[task.assigned_model] = models.get(task.assigned_model, 0) + 1
        return OrchestrationReport(
            root_id=root.id,
            objective=objective or root.title,
            verdict=verdict,
            runs=runs,
            issues=issues,
            tasks=[task.to_dict() for task in children],
            models=models,
            repair_rounds=rounds,
        )
