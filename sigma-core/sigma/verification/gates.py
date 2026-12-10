"""Independent quality gates.

A gate passes only when every required criterion has positive evidence. A
criterion with neither a check nor evidence fails closed; an exception inside a
check is a failure with its reason recorded, never a silent pass.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from ..util import utc_now
from .evidence import StatusRegistry


@dataclass
class Criterion:
    id: str
    description: str
    check: Callable[[], bool] | None = None
    evidence_id: str | None = None
    required: bool = True


@dataclass
class CriterionResult:
    id: str
    description: str
    passed: bool
    reason: str = ""
    evidence_id: str | None = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "description": self.description,
            "passed": self.passed,
            "reason": self.reason,
            "evidence_id": self.evidence_id,
        }


@dataclass
class GateReport:
    name: str
    results: list[CriterionResult] = field(default_factory=list)
    passed: bool = False
    started_at: str = ""
    finished_at: str = ""

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "passed": self.passed,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "results": [result.to_dict() for result in self.results],
        }

    def render(self) -> str:
        lines = [f"Quality gate: {self.name} -> {'PASS' if self.passed else 'FAIL'}"]
        for result in self.results:
            mark = "PASS" if result.passed else "FAIL"
            lines.append(f"  [{mark}] {result.description}" + (f" ({result.reason})" if result.reason else ""))
        return "\n".join(lines)


class QualityGate:
    def __init__(self, name: str) -> None:
        self.name = name
        self._criteria: list[Criterion] = []

    def add(
        self,
        description: str,
        *,
        check: Callable[[], bool] | None = None,
        evidence_id: str | None = None,
        required: bool = True,
        criterion_id: str | None = None,
    ) -> Criterion:
        if check is None and evidence_id is None:
            raise ValueError("a criterion needs a check or an evidence_id")
        criterion = Criterion(
            id=criterion_id or f"crit_{len(self._criteria) + 1}",
            description=description,
            check=check,
            evidence_id=evidence_id,
            required=required,
        )
        self._criteria.append(criterion)
        return criterion

    @property
    def criteria(self) -> list[Criterion]:
        return list(self._criteria)

    def evaluate(self, evidence_store: StatusRegistry | None = None) -> GateReport:
        started = utc_now()
        results: list[CriterionResult] = []
        for criterion in self._criteria:
            passed = False
            reason = ""
            if criterion.evidence_id is not None:
                if evidence_store is None:
                    reason = "evidence store not provided; cannot verify"
                else:
                    record = evidence_store.get_evidence(criterion.evidence_id)
                    if record is None:
                        reason = f"evidence {criterion.evidence_id!r} not found"
                    elif record.kind in {"test", "benchmark", "environment"} and record.exit_code != 0:
                        reason = f"evidence exit_code={record.exit_code}"
                    else:
                        passed = True
            elif criterion.check is not None:
                try:
                    passed = bool(criterion.check())
                    if not passed:
                        reason = "check returned false"
                except Exception as exc:
                    passed = False
                    reason = f"check raised {type(exc).__name__}: {exc}"
            results.append(
                CriterionResult(
                    id=criterion.id,
                    description=criterion.description,
                    passed=passed,
                    reason=reason,
                    evidence_id=criterion.evidence_id,
                )
            )
        required = [criterion for criterion in self._criteria if criterion.required]
        passed_all = bool(required) and all(
            result.passed
            for criterion, result in zip(self._criteria, results)
            if criterion.required
        )
        return GateReport(
            name=self.name,
            results=results,
            passed=passed_all,
            started_at=started,
            finished_at=utc_now(),
        )
