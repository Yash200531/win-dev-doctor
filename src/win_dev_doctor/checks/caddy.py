"""Check that Caddy is available on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _caddy_version() -> str | None:
    """Return the tool's version string, or None when it cannot be read."""
    try:
        proc = subprocess.run(
            ["caddy", *["version"]],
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


class CaddyCheck(BaseCheck):
    id = "caddy"
    name = "Caddy"
    category = "toolchain"
    description = "Check whether Caddy is on PATH and report its version."
    order = 55

    def run(self) -> CheckResult:
        if not shutil.which("caddy"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="Caddy is not installed or not on PATH (skipped)",
                fix_hint="Install Caddy and ensure the `caddy` executable is on PATH.",
            )

        version = _caddy_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="Caddy is on PATH but its version output could not be read",
                fix_hint="Run `caddy version` in a terminal to see the error, or reinstall Caddy.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"Caddy is installed ({version})",
        )
