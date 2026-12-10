"""Check that Volta is available on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _volta_version() -> str | None:
    """Return the tool's version string, or None when it cannot be read."""
    try:
        proc = subprocess.run(
            ["volta", "--version"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    output = (proc.stdout or proc.stderr).strip()
    return output.splitlines()[0] if output else None


class VoltaCheck(BaseCheck):
    id = "volta"
    name = "Volta"
    category = "toolchain"
    description = "Check whether Volta is on PATH and report its version."
    order = 51

    def run(self) -> CheckResult:
        if not shutil.which("volta"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="Volta is not installed or not on PATH (skipped)",
                fix_hint="Install Volta and ensure the `volta` executable is on PATH.",
            )

        version = _volta_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="Volta is on PATH but its version output could not be read",
                fix_hint="Run `volta --version` in a terminal to see the error, or reinstall Volta.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"Volta is installed ({version})",
        )
