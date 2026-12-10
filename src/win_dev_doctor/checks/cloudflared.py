"""Check that cloudflared is available on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _cloudflared_version() -> str | None:
    """Return cloudflared's version string, or None when it cannot be read."""
    try:
        proc = subprocess.run(
            ["cloudflared", "--version"],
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


class CloudflaredCheck(BaseCheck):
    id = "cloudflared"
    name = "cloudflared"
    category = "toolchain"
    description = "Check whether cloudflared is on PATH and report its version."
    order = 56

    def run(self) -> CheckResult:
        if not shutil.which("cloudflared"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="cloudflared is not installed or not on PATH (skipped)",
                fix_hint="Install cloudflared using Cloudflare's official installation instructions.",
            )

        version = _cloudflared_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="cloudflared is on PATH but its version output could not be read",
                fix_hint=(
                    "Run `cloudflared --version` in a terminal to see the error, or reinstall cloudflared."
                ),
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"cloudflared is installed ({version})",
        )
