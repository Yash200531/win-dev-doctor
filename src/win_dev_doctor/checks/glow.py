"""Report whether Glow is available on PATH."""

from __future__ import annotations

from win_dev_doctor.checks.dev_tools import _probe_tool
from win_dev_doctor.models import BaseCheck, CheckResult, Status


class GlowCheck(BaseCheck):
    id = "glow"
    name = "Glow"
    category = "toolchain"
    description = "Check for Glow, the terminal Markdown reader."
    order = 82

    def run(self) -> CheckResult:
        version = _probe_tool("glow", ["glow", "--version"])
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="Glow is unavailable (glow --version did not succeed)",
                fix_hint="See https://github.com/charmbracelet/glow#installation if you use Glow.",
            )
        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=version,
        )
