"""Tests for the lazydocker check."""

from __future__ import annotations

from win_dev_doctor.checks import lazydocker
from win_dev_doctor.models import Status

VERSION = "lazydocker 1.2.3"


def test_missing_tool_is_information(monkeypatch) -> None:
    monkeypatch.setattr(lazydocker.shutil, "which", lambda binary: None)

    result = lazydocker.LazyDockerCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary


def test_installed_tool_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(lazydocker.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(lazydocker, "_lazydocker_version", lambda: VERSION)

    result = lazydocker.LazyDockerCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(lazydocker.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(lazydocker, "_lazydocker_version", lambda: None)

    result = lazydocker.LazyDockerCheck().run()

    assert result.status is Status.WARN
    assert "could not be read" in result.summary


def test_version_reads_first_output_line(monkeypatch) -> None:
    class Proc:
        returncode = 0
        stdout = f"{VERSION}\nadditional details\n"
        stderr = ""

    monkeypatch.setattr(lazydocker.subprocess, "run", lambda *args, **kwargs: Proc())

    assert lazydocker._lazydocker_version() == VERSION


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(lazydocker.subprocess, "run", lambda *args, **kwargs: Proc())

    assert lazydocker._lazydocker_version() is None


def test_version_is_none_when_tool_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(lazydocker.subprocess, "run", fail)

    assert lazydocker._lazydocker_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "lazydocker" in {check.id for check in discover_checks()}
