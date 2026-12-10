"""Check that lazydocker is available on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _lazydocker_version() -> str | None:
    """Return the tool's version string, or None when it cannot be read."""
    try:
        proc = subprocess.run(
            ["lazydocker", "--version"],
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


class LazyDockerCheck(BaseCheck):
    id = "lazydocker"
    name = "lazydocker"
    category = "toolchain"
    description = "Check whether lazydocker is on PATH and report its version."
    order = 52

    def run(self) -> CheckResult:
        if not shutil.which("lazydocker"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="lazydocker is not installed or not on PATH (skipped)",
                fix_hint="Install lazydocker and ensure the `lazydocker` executable is on PATH.",
            )

        version = _lazydocker_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="lazydocker is on PATH but its version output could not be read",
                fix_hint=(
                    "Run `lazydocker --version` in a terminal to see the error, or reinstall lazydocker."
                ),
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"lazydocker is installed ({version})",
        )
