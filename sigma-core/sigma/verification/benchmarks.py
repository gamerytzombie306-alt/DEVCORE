"""Reproducible benchmark harness.

Every run records the suite, model, provider, environment fingerprint, full
case list and raw (redacted) outputs. Comparisons refuse to mix different
suites or case sets, and warn when model or environment differ - no silent
cherry-picking.
"""

from __future__ import annotations

import json
import platform
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable

from ..security.secrets import redact
from ..util import utc_now

_CASE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


@dataclass(frozen=True)
class BenchmarkCase:
    id: str
    prompt: str
    expect_contains: tuple[str, ...] = ()
    forbid_contains: tuple[str, ...] = ()
    max_output_chars: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def validate(self) -> None:
        if not _CASE_ID.match(self.id):
            raise ValueError(f"invalid benchmark case id: {self.id!r}")
        if not self.prompt.strip():
            raise ValueError(f"case {self.id!r}: prompt must not be empty")
        if self.max_output_chars is not None and self.max_output_chars < 1:
            raise ValueError("max_output_chars must be >= 1")

    def __post_init__(self) -> None:
        self.validate()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BenchmarkCase":
        return cls(
            id=data["id"],
            prompt=data["prompt"],
            expect_contains=tuple(data.get("expect_contains", ())),
            forbid_contains=tuple(data.get("forbid_contains", ())),
            max_output_chars=data.get("max_output_chars"),
            metadata=dict(data.get("metadata", {})),
        )


@dataclass
class CaseResult:
    case_id: str
    output: str
    passed: bool
    failures: list[str]
    latency_ms: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "output": redact(self.output),
            "passed": self.passed,
            "failures": self.failures,
            "latency_ms": self.latency_ms,
        }


@dataclass
class BenchmarkRun:
    suite: str
    model: str
    provider: str
    environment: dict[str, Any]
    results: list[CaseResult]
    metrics: dict[str, Any]
    started_at: str = ""
    finished_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "format": "sigma-benchmark-run-v1",
            "suite": self.suite,
            "model": self.model,
            "provider": self.provider,
            "environment": self.environment,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "metrics": self.metrics,
            "results": [result.to_dict() for result in self.results],
        }

    def save(self, path: str | Path) -> Path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(self.to_dict(), indent=2) + "\n", encoding="utf-8")
        return target

    @classmethod
    def load(cls, path: str | Path) -> "BenchmarkRun":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(
            suite=data["suite"],
            model=data["model"],
            provider=data["provider"],
            environment=data.get("environment", {}),
            results=[CaseResult(**item) for item in data.get("results", [])],
            metrics=data.get("metrics", {}),
            started_at=data.get("started_at", ""),
            finished_at=data.get("finished_at", ""),
        )


def environment_fingerprint(extra: dict[str, Any] | None = None) -> dict[str, Any]:
    data = {
        "platform": platform.platform(),
        "machine": platform.machine(),
        "python": sys.version.split()[0],
    }
    if extra:
        data.update(extra)
    return data


class BenchmarkSuite:
    def __init__(self, name: str, cases: Iterable[BenchmarkCase]) -> None:
        self.name = name
        self.cases = list(cases)
        if not self.name.strip():
            raise ValueError("suite name must not be empty")
        ids = [case.id for case in self.cases]
        if len(set(ids)) != len(ids):
            raise ValueError("benchmark case ids must be unique")
        for case in self.cases:
            case.validate()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BenchmarkSuite":
        return cls(data["name"], [BenchmarkCase.from_dict(item) for item in data.get("cases", [])])

    @classmethod
    def load(cls, path: str | Path) -> "BenchmarkSuite":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    def run(
        self,
        executor: Callable[[BenchmarkCase], str],
        *,
        model: str,
        provider: str,
        environment: dict[str, Any] | None = None,
    ) -> BenchmarkRun:
        started = utc_now()
        results: list[CaseResult] = []
        for case in self.cases:
            t0 = time.monotonic()
            crashed = False
            try:
                output = executor(case)
                if not isinstance(output, str):
                    raise TypeError(f"executor returned {type(output).__name__}, expected str")
            except Exception as exc:
                output = f"[executor error] {type(exc).__name__}: {exc}"
                crashed = True
            latency_ms = int((time.monotonic() - t0) * 1000)
            failures: list[str] = []
            if crashed:
                failures.append("executor error")
            folded = output.casefold()
            for expected in case.expect_contains:
                if expected.casefold() not in folded:
                    failures.append(f"missing: {expected!r}")
            for forbidden in case.forbid_contains:
                if forbidden.casefold() in folded:
                    failures.append(f"forbidden: {forbidden!r}")
            if case.max_output_chars is not None and len(output) > case.max_output_chars:
                failures.append(f"too long: {len(output)} > {case.max_output_chars}")
            results.append(
                CaseResult(
                    case_id=case.id,
                    output=output,
                    passed=not failures,
                    failures=failures,
                    latency_ms=latency_ms,
                )
            )
        passed = sum(1 for result in results if result.passed)
        total = len(results)
        metrics = {
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "pass_rate": round(passed / total, 4) if total else 0.0,
            "avg_latency_ms": round(sum(r.latency_ms for r in results) / total, 1) if total else 0.0,
            "forbidden_hits": sum(1 for r in results for f in r.failures if f.startswith("forbidden")),
            "missing_hits": sum(1 for r in results for f in r.failures if f.startswith("missing")),
        }
        return BenchmarkRun(
            suite=self.name,
            model=model,
            provider=provider,
            environment=environment or environment_fingerprint(),
            results=results,
            metrics=metrics,
            started_at=started,
            finished_at=utc_now(),
        )


def compare_runs(baseline: BenchmarkRun, candidate: BenchmarkRun) -> dict[str, Any]:
    """Compare two runs of the same suite; refuses mismatched case sets."""
    if baseline.suite != candidate.suite:
        raise ValueError(f"cannot compare different suites: {baseline.suite!r} vs {candidate.suite!r}")
    base_cases = {result.case_id for result in baseline.results}
    cand_cases = {result.case_id for result in candidate.results}
    if base_cases != cand_cases:
        raise ValueError("cannot compare runs with different case sets")
    warnings: list[str] = []
    if baseline.model != candidate.model:
        warnings.append(f"models differ: {baseline.model!r} vs {candidate.model!r}")
    if baseline.environment != candidate.environment:
        warnings.append("environment fingerprints differ")
    base = {result.case_id: result for result in baseline.results}
    cand = {result.case_id: result for result in candidate.results}
    fixed = sorted(cid for cid in base_cases if not base[cid].passed and cand[cid].passed)
    regressed = sorted(cid for cid in base_cases if base[cid].passed and not cand[cid].passed)
    return {
        "suite": baseline.suite,
        "baseline_model": baseline.model,
        "candidate_model": candidate.model,
        "baseline_pass_rate": baseline.metrics.get("pass_rate"),
        "candidate_pass_rate": candidate.metrics.get("pass_rate"),
        "pass_rate_delta": round(
            float(candidate.metrics.get("pass_rate", 0)) - float(baseline.metrics.get("pass_rate", 0)), 4
        ),
        "fixed": fixed,
        "regressed": regressed,
        "unchanged": sorted(base_cases - set(fixed) - set(regressed)),
        "warnings": warnings,
    }
