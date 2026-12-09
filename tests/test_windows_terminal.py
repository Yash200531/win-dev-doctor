"""Tests for Windows Terminal settings health check."""

from __future__ import annotations

import json

from win_dev_doctor.checks import windows_terminal
from win_dev_doctor.models import Status


def _set_windows(monkeypatch) -> None:
    monkeypatch.setattr(windows_terminal.platform, "system", lambda: "Windows")
    monkeypatch.setattr(windows_terminal.os, "name", "nt")


def _settings_path(tmp_path):
    return tmp_path.joinpath(*windows_terminal.SETTINGS_RELATIVE_PATH)


def test_windows_terminal_skips_non_windows(monkeypatch) -> None:
    monkeypatch.setattr(windows_terminal.platform, "system", lambda: "Linux")
    monkeypatch.setattr(windows_terminal.os, "name", "posix")

    result = windows_terminal.WindowsTerminalCheck().run()

    assert result.status is Status.INFO
    assert "skipped on non-Windows" in result.summary


def test_windows_terminal_skips_when_os_name_is_not_nt(monkeypatch) -> None:
    monkeypatch.setattr(windows_terminal.platform, "system", lambda: "Windows")
    monkeypatch.setattr(windows_terminal.os, "name", "posix")

    result = windows_terminal.WindowsTerminalCheck().run()

    assert result.status is Status.INFO
    assert "skipped on non-Windows" in result.summary


def test_windows_terminal_not_installed(monkeypatch, tmp_path) -> None:
    _set_windows(monkeypatch)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))

    result = windows_terminal.WindowsTerminalCheck().run()

    assert result.status is Status.INFO
    assert result.summary == "Windows Terminal not installed."


def test_windows_terminal_invalid_json_fails(monkeypatch, tmp_path) -> None:
    _set_windows(monkeypatch)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    settings_path = _settings_path(tmp_path)
    settings_path.parent.mkdir(parents=True)
    settings_path.write_text("{ invalid json", encoding="utf-8")

    result = windows_terminal.WindowsTerminalCheck().run()

    assert result.status is Status.FAIL
    assert str(settings_path) in result.summary
    assert "parse" in result.summary.lower() or "line" in result.summary.lower()


def test_windows_terminal_valid_json_passes(monkeypatch, tmp_path) -> None:
    _set_windows(monkeypatch)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    settings_path = _settings_path(tmp_path)
    settings_path.parent.mkdir(parents=True)
    settings_path.write_text(json.dumps({"profiles": {"defaults": {}}}), encoding="utf-8")

    result = windows_terminal.WindowsTerminalCheck().run()

    assert result.status is Status.OK
    assert str(settings_path) in result.summary
