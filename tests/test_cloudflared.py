"""Tests for the cloudflared check."""

from __future__ import annotations

from win_dev_doctor.checks import cloudflared
from win_dev_doctor.models import Status

VERSION = "cloudflared version 2026.1.0"


def test_missing_tool_is_information(monkeypatch) -> None:
    monkeypatch.setattr(cloudflared.shutil, "which", lambda binary: None)

    result = cloudflared.CloudflaredCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary


def test_installed_tool_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(cloudflared.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(cloudflared, "_cloudflared_version", lambda: VERSION)

    result = cloudflared.CloudflaredCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(cloudflared.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(cloudflared, "_cloudflared_version", lambda: None)

    result = cloudflared.CloudflaredCheck().run()

    assert result.status is Status.WARN
    assert "could not be read" in result.summary


def test_version_uses_cloudflared_version_flag(monkeypatch) -> None:
    class Proc:
        returncode = 0
        stdout = f"{VERSION}\nadditional details\n"
        stderr = ""

    def fake_run(args, **kwargs):
        assert args == ["cloudflared", "--version"]
        assert kwargs["timeout"] == 3
        return Proc()

    monkeypatch.setattr(cloudflared.subprocess, "run", fake_run)

    assert cloudflared._cloudflared_version() == VERSION


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(cloudflared.subprocess, "run", lambda *args, **kwargs: Proc())

    assert cloudflared._cloudflared_version() is None


def test_version_is_none_when_tool_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(cloudflared.subprocess, "run", fail)

    assert cloudflared._cloudflared_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "cloudflared" in {check.id for check in discover_checks()}
