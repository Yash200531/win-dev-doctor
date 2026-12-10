"""Check that k9s is available on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _k9s_version() -> str | None:
    """Return the tool's version string, or None when it cannot be read."""
    try:
        proc = subprocess.run(
            ["k9s", "version"],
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


class K9sCheck(BaseCheck):
    id = "k9s"
    name = "k9s"
    category = "toolchain"
    description = "Check whether k9s is on PATH and report its version."
    order = 53

    def run(self) -> CheckResult:
        if not shutil.which("k9s"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="k9s is not installed or not on PATH (skipped)",
                fix_hint="Install k9s and ensure the `k9s` executable is on PATH.",
            )

        version = _k9s_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="k9s is on PATH but its version output could not be read",
                fix_hint="Run `k9s version` in a terminal to see the error, or reinstall k9s.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"k9s is installed ({version})",
        )
