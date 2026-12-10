"""Check pip configuration files for invalid custom index URLs."""

from __future__ import annotations

import configparser
import os
from pathlib import Path

from win_dev_doctor.models import BaseCheck, CheckResult, Status

INDEX_URL_KEYS = {"index-url", "extra-index-url"}


def _config_paths() -> list[Path]:
    paths: list[Path] = []
    app_data = os.environ.get("APPDATA")
    if app_data:
        paths.append(Path(app_data, "pip", "pip.ini"))

    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        paths.append(Path(local_app_data, "pip", "pip.conf"))

    project_dir = Path.cwd()
    paths.extend((project_dir / "pip.ini", project_dir / "pip.conf"))
    return list(dict.fromkeys(paths))


class PipConfigCheck(BaseCheck):
    id = "pip-config"
    name = "pip Configuration"
    category = "toolchain"
    description = "Check pip configuration files for malformed package index URLs."
    order = 44

    def run(self) -> CheckResult:
        config_paths = [path for path in _config_paths() if path.is_file()]
        if not config_paths:
            return CheckResult(
                self.id,
                self.name,
                self.category,
                Status.INFO,
                "No pip config file found",
            )

        invalid_urls: list[str] = []
        read_errors: list[str] = []
        for path in config_paths:
            parser = configparser.ConfigParser(interpolation=None)
            try:
                with path.open(encoding="utf-8") as config_file:
                    parser.read_file(config_file)
            except (OSError, UnicodeDecodeError, configparser.Error) as exc:
                read_errors.append(f"{path}: {exc}")
                continue

            keys_seen: set[tuple[str, str]] = set()
            options = list(parser.defaults().items())
            for section in parser.sections():
                options.extend(parser.items(section, raw=True))

            for key, value in options:
                normalized_key = key.lower().replace("_", "-")
                if normalized_key not in INDEX_URL_KEYS or (normalized_key, value) in keys_seen:
                    continue
                keys_seen.add((normalized_key, value))
                url = value.strip()
                if not url.lower().startswith(("http://", "https://")):
                    invalid_urls.append(f"{path}: {key} has invalid URL {value!r}")

        if invalid_urls:
            return CheckResult(
                self.id,
                self.name,
                self.category,
                Status.FAIL,
                f"Invalid pip index URL(s): {'; '.join(invalid_urls)}",
                details=invalid_urls,
            )
        if read_errors:
            return CheckResult(
                self.id,
                self.name,
                self.category,
                Status.WARN,
                f"Could not read pip config file(s): {'; '.join(read_errors)}",
                details=read_errors,
            )

        return CheckResult(
            self.id,
            self.name,
            self.category,
            Status.OK,
            f"Pip index URL(s) are valid in {len(config_paths)} config file(s)",
        )
