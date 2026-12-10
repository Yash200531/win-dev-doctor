"""Tests for the Glow toolchain check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import dev_tools
from win_dev_doctor.checks.glow import GlowCheck
from win_dev_doctor.models import Status
from win_dev_doctor.registry import discover_checks


def test_glow_missing_is_informational(monkeypatch) -> None:
    monkeypatch.setattr(dev_tools.shutil, "which", lambda binary: None)

    result = GlowCheck().run()

    assert result.status is Status.INFO


def test_glow_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(dev_tools.shutil, "which", lambda binary: f"/usr/bin/{binary}")

    def run(command, **kwargs):
        assert command == ["glow", "--version"]
        assert kwargs["timeout"] == 3
        return subprocess.CompletedProcess(command, 0, "glow version 2.1.1\n", "")

    monkeypatch.setattr(dev_tools.subprocess, "run", run)

    result = GlowCheck().run()

    assert result.status is Status.OK
    assert result.summary == "glow version 2.1.1"


def test_glow_check_is_discovered() -> None:
    assert "glow" in {check.id for check in discover_checks()}
