"""Check that watchexec is available on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _watchexec_version() -> str | None:
    """Return the tool's version string, or None when it cannot be read."""
    try:
        proc = subprocess.run(
            ["watchexec", *["--version"]],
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


class WatchexecCheck(BaseCheck):
    id = "watchexec"
    name = "watchexec"
    category = "toolchain"
    description = "Check whether watchexec is on PATH and report its version."
    order = 56

    def run(self) -> CheckResult:
        if not shutil.which("watchexec"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="watchexec is not installed or not on PATH (skipped)",
                fix_hint="Install watchexec and ensure the `watchexec` executable is on PATH.",
            )

        version = _watchexec_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="watchexec is on PATH but its version output could not be read",
                fix_hint="Run `watchexec --version` in a terminal to see the error, or reinstall watchexec.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"watchexec is installed ({version})",
        )
