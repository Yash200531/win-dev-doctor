"""Check that pre-commit is available on PATH and report its version."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _pre_commit_version() -> str | None:
    """Return pre-commit's version string, or None when it cannot be read."""
    try:
        proc = subprocess.run(
            ["pre-commit", "--version"],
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


class PreCommitCheck(BaseCheck):
    id = "pre-commit"
    name = "pre-commit"
    category = "toolchain"
    description = "Check whether pre-commit is on PATH and report its version."
    order = 57

    def run(self) -> CheckResult:
        if not shutil.which("pre-commit"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="pre-commit is not installed or not on PATH (skipped)",
                fix_hint="Install pre-commit and ensure the executable is on PATH.",
            )

        version = _pre_commit_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="pre-commit is on PATH but its version output could not be read",
                fix_hint=(
                    "Run pre-commit --version in a terminal to inspect the error, "
                    "or reinstall pre-commit."
                ),
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"pre-commit is installed ({version})",
        )
