"""Tests for the Poetry toolchain check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import dev_tools
from win_dev_doctor.checks.poetry_tool import PoetryCheck
from win_dev_doctor.models import Status
from win_dev_doctor.registry import discover_checks


def test_poetry_missing_is_informational(monkeypatch) -> None:
    monkeypatch.setattr(dev_tools.shutil, "which", lambda binary: None)

    result = PoetryCheck().run()

    assert result.status is Status.INFO


def test_poetry_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(dev_tools.shutil, "which", lambda binary: f"/usr/bin/{binary}")

    def run(command, **kwargs):
        assert command == ["poetry", "--version"]
        assert kwargs["timeout"] == 3
        return subprocess.CompletedProcess(command, 0, "Poetry (version 2.2.0)\n", "")

    monkeypatch.setattr(dev_tools.subprocess, "run", run)

    result = PoetryCheck().run()

    assert result.status is Status.OK
    assert result.summary == "Poetry (version 2.2.0)"


def test_poetry_check_is_discovered() -> None:
    assert "poetry" in {check.id for check in discover_checks()}
