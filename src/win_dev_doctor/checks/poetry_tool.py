"""Report whether Poetry is available on PATH."""

from __future__ import annotations

from win_dev_doctor.checks.dev_tools import _probe_tool
from win_dev_doctor.models import BaseCheck, CheckResult, Status


class PoetryCheck(BaseCheck):
    id = "poetry"
    name = "Poetry"
    category = "toolchain"
    description = "Check for Poetry, the Python dependency and environment manager."
    order = 81

    def run(self) -> CheckResult:
        version = _probe_tool("poetry", ["poetry", "--version"])
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="Poetry is unavailable (poetry --version did not succeed)",
                fix_hint="See https://python-poetry.org/docs/#installation if you use Poetry.",
            )
        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=version,
        )
