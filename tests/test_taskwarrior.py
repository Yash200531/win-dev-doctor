"""Tests for the Taskwarrior check."""

from __future__ import annotations

from win_dev_doctor.checks import taskwarrior
from win_dev_doctor.models import Status

VERSION = "Taskwarrior 3.4.1"


def test_missing_taskwarrior_is_information(monkeypatch) -> None:
    monkeypatch.setattr(taskwarrior.shutil, "which", lambda binary: None)

    result = taskwarrior.TaskwarriorCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary


def test_installed_taskwarrior_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(taskwarrior.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(taskwarrior, "_taskwarrior_version", lambda: VERSION)

    result = taskwarrior.TaskwarriorCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(taskwarrior.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(taskwarrior, "_taskwarrior_version", lambda: None)

    result = taskwarrior.TaskwarriorCheck().run()

    assert result.status is Status.WARN
    assert "could not be read" in result.summary


def test_version_reads_first_output_line(monkeypatch) -> None:
    class Proc:
        returncode = 0
        stdout = f"{VERSION}\nadditional details\n"
        stderr = ""

    monkeypatch.setattr(taskwarrior.subprocess, "run", lambda *args, **kwargs: Proc())

    assert taskwarrior._taskwarrior_version() == VERSION


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(taskwarrior.subprocess, "run", lambda *args, **kwargs: Proc())

    assert taskwarrior._taskwarrior_version() is None


def test_version_is_none_when_task_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(taskwarrior.subprocess, "run", fail)

    assert taskwarrior._taskwarrior_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "taskwarrior" in {check.id for check in discover_checks()}
