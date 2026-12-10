"""Check that tldr is available on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _tldr_version() -> str | None:
    """Return the tool's version string, or None when it cannot be read."""
    try:
        proc = subprocess.run(
            ["tldr", "--version"],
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


class TldrCheck(BaseCheck):
    id = "tldr"
    name = "tldr"
    category = "toolchain"
    description = "Check whether tldr is on PATH and report its version."
    order = 50

    def run(self) -> CheckResult:
        if not shutil.which("tldr"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="tldr is not installed or not on PATH (skipped)",
                fix_hint="Install tldr and ensure the `tldr` executable is on PATH.",
            )

        version = _tldr_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="tldr is on PATH but its version output could not be read",
                fix_hint="Run `tldr --version` in a terminal to see the error, or reinstall tldr.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"tldr is installed ({version})",
        )
