"""Tests for pip configuration health check."""

from __future__ import annotations

from pathlib import Path

from win_dev_doctor.checks import pip_config
from win_dev_doctor.models import Status


def _pip_config_paths(tmp_path, monkeypatch) -> tuple[Path, Path, Path, Path]:
    app_data = tmp_path / "appdata"
    local_app_data = tmp_path / "localappdata"
    project_dir = tmp_path / "project"
    monkeypatch.setenv("APPDATA", str(app_data))
    monkeypatch.setenv("LOCALAPPDATA", str(local_app_data))
    monkeypatch.setattr(Path, "cwd", lambda: project_dir)
    return (
        app_data / "pip" / "pip.ini",
        local_app_data / "pip" / "pip.conf",
        project_dir / "pip.ini",
        project_dir / "pip.conf",
    )


def test_no_pip_config_is_info(tmp_path, monkeypatch) -> None:
    _pip_config_paths(tmp_path, monkeypatch)

    result = pip_config.PipConfigCheck().run()

    assert result.status is Status.INFO
    assert result.summary == "No pip config file found"


def test_valid_index_url_is_ok(tmp_path, monkeypatch) -> None:
    app_config, *_ = _pip_config_paths(tmp_path, monkeypatch)
    app_config.parent.mkdir(parents=True)
    app_config.write_text("[global]\nindex-url = https://packages.example/simple\n", encoding="utf-8")

    result = pip_config.PipConfigCheck().run()

    assert result.status is Status.OK


def test_non_url_index_url_fails_with_path_and_key(tmp_path, monkeypatch) -> None:
    app_config, *_ = _pip_config_paths(tmp_path, monkeypatch)
    app_config.parent.mkdir(parents=True)
    app_config.write_text("[global]\nindex-url = file:///packages\n", encoding="utf-8")

    result = pip_config.PipConfigCheck().run()

    assert result.status is Status.FAIL
    assert str(app_config) in result.summary
    assert "index-url" in result.summary


def test_empty_index_url_fails(tmp_path, monkeypatch) -> None:
    app_config, *_ = _pip_config_paths(tmp_path, monkeypatch)
    app_config.parent.mkdir(parents=True)
    app_config.write_text("[global]\nindex-url =\n", encoding="utf-8")

    result = pip_config.PipConfigCheck().run()

    assert result.status is Status.FAIL
    assert "index-url" in result.summary


def test_unreadable_config_warns(tmp_path, monkeypatch) -> None:
    app_config, *_ = _pip_config_paths(tmp_path, monkeypatch)
    app_config.parent.mkdir(parents=True)
    app_config.write_text("[global]\nindex-url = https://packages.example/simple\n", encoding="utf-8")
    original_open = Path.open

    def deny_config_read(path: Path, *args, **kwargs):
        if path == app_config:
            raise PermissionError("access denied")
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", deny_config_read)

    result = pip_config.PipConfigCheck().run()

    assert result.status is Status.WARN
    assert str(app_config) in result.summary
    assert "access denied" in result.summary
