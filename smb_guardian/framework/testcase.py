from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable

from smb_guardian.framework.client import SmbClient
from smb_guardian.framework.config import GuardianConfig


@dataclass(frozen=True)
class CaseContext:
    config: GuardianConfig
    client: SmbClient
    workdir: str
    local_empty_file: str
    local_small_file: str

    def path(self, name: str) -> str:
        return f"{self.workdir}/{name}"


@dataclass(frozen=True)
class TestCase:
    name: str
    command: str
    run: Callable[[CaseContext], None]
    feature: str | None = None


@dataclass
class CaseResult:
    name: str
    command: str
    status: str
    duration_seconds: float
    message: str = ""
    feature: str | None = None


@dataclass
class SuiteResult:
    results: list[CaseResult] = field(default_factory=list)

    @property
    def passed(self) -> int:
        return sum(1 for result in self.results if result.status == "PASS")

    @property
    def failed(self) -> int:
        return sum(1 for result in self.results if result.status == "FAIL")

    @property
    def skipped(self) -> int:
        return sum(1 for result in self.results if result.status == "SKIP")


class SkipCase(Exception):
    pass


def run_case(case: TestCase, context: CaseContext) -> CaseResult:
    start = time.monotonic()
    if case.feature and not context.config.features.get(case.feature, False):
        return CaseResult(
            name=case.name,
            command=case.command,
            status="SKIP",
            duration_seconds=0.0,
            message=f"feature disabled: {case.feature}",
            feature=case.feature,
        )

    try:
        case.run(context)
        status = "PASS"
        message = ""
    except SkipCase as exc:
        status = "SKIP"
        message = str(exc)
    except Exception as exc:
        status = "FAIL"
        message = str(exc)

    return CaseResult(
        name=case.name,
        command=case.command,
        status=status,
        duration_seconds=time.monotonic() - start,
        message=message,
        feature=case.feature,
    )
