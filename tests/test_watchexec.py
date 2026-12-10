"""Tests for the watchexec check."""

from __future__ import annotations

from win_dev_doctor.checks import watchexec
from win_dev_doctor.models import Status

VERSION = "watchexec 1.2.3"


def test_missing_tool_is_information(monkeypatch) -> None:
    monkeypatch.setattr(watchexec.shutil, "which", lambda binary: None)

    result = watchexec.WatchexecCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary


def test_installed_tool_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(watchexec.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(watchexec, "_watchexec_version", lambda: VERSION)

    result = watchexec.WatchexecCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(watchexec.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(watchexec, "_watchexec_version", lambda: None)

    result = watchexec.WatchexecCheck().run()

    assert result.status is Status.WARN
    assert "could not be read" in result.summary


def test_version_reads_first_output_line(monkeypatch) -> None:
    class Proc:
        returncode = 0
        stdout = f"{VERSION}\nadditional details\n"
        stderr = ""

    monkeypatch.setattr(watchexec.subprocess, "run", lambda *args, **kwargs: Proc())

    assert watchexec._watchexec_version() == VERSION


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(watchexec.subprocess, "run", lambda *args, **kwargs: Proc())

    assert watchexec._watchexec_version() is None


def test_version_is_none_when_tool_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(watchexec.subprocess, "run", fail)

    assert watchexec._watchexec_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "watchexec" in {check.id for check in discover_checks()}
