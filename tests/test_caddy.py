"""Tests for the Caddy check."""

from __future__ import annotations

from win_dev_doctor.checks import caddy
from win_dev_doctor.models import Status

VERSION = "Caddy 1.2.3"


def test_missing_tool_is_information(monkeypatch) -> None:
    monkeypatch.setattr(caddy.shutil, "which", lambda binary: None)

    result = caddy.CaddyCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary


def test_installed_tool_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(caddy.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(caddy, "_caddy_version", lambda: VERSION)

    result = caddy.CaddyCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(caddy.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(caddy, "_caddy_version", lambda: None)

    result = caddy.CaddyCheck().run()

    assert result.status is Status.WARN
    assert "could not be read" in result.summary


def test_version_reads_first_output_line(monkeypatch) -> None:
    class Proc:
        returncode = 0
        stdout = f"{VERSION}\nadditional details\n"
        stderr = ""

    monkeypatch.setattr(caddy.subprocess, "run", lambda *args, **kwargs: Proc())

    assert caddy._caddy_version() == VERSION


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(caddy.subprocess, "run", lambda *args, **kwargs: Proc())

    assert caddy._caddy_version() is None


def test_version_is_none_when_tool_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(caddy.subprocess, "run", fail)

    assert caddy._caddy_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "caddy" in {check.id for check in discover_checks()}
