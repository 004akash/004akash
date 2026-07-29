"""Configuration loading from YAML files and environment variables."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any


logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class Settings:
    """Validated settings used by Guardian Core."""

    application_name: str = "Guardian Platform"
    environment: str = "development"
    logging_level: str = "INFO"
    logging_directory: str = "logs"
    telemetry_retention_limit: int = 10_000
    jwt_secret: str = ""
    token_ttl_seconds: int = 900
    password_iterations: int = 600_000


class ConfigurationError(ValueError):
    """Raised when configuration content is malformed."""


class ConfigManager:
    """Loads YAML settings and applies `GUARDIAN_` environment overrides."""

    @staticmethod
    def load(path: str | Path) -> Settings:
        """Load settings from *path*, raising ConfigurationError on invalid input."""
        try:
            with Path(path).open("r", encoding="utf-8") as config_file:
                raw = ConfigManager._parse_yaml(config_file.read())
        except OSError as exc:
            logger.exception("Unable to load configuration from %s", path)
            raise ConfigurationError(f"Unable to load configuration: {path}") from exc
        try:
            app, log, telemetry, security = (raw.get("application", {}), raw.get("logging", {}),
                                             raw.get("telemetry", {}), raw.get("security", {}))
            return Settings(
                application_name=os.getenv("GUARDIAN_APPLICATION_NAME", app.get("name", "Guardian Platform")),
                environment=os.getenv("GUARDIAN_ENVIRONMENT", app.get("environment", "development")),
                logging_level=os.getenv("GUARDIAN_LOGGING_LEVEL", log.get("level", "INFO")),
                logging_directory=os.getenv("GUARDIAN_LOGGING_DIRECTORY", log.get("directory", "logs")),
                telemetry_retention_limit=int(os.getenv("GUARDIAN_TELEMETRY_RETENTION_LIMIT", telemetry.get("retention_limit", 10_000))),
                jwt_secret=os.getenv("GUARDIAN_JWT_SECRET", security.get("jwt_secret", "")),
                token_ttl_seconds=int(os.getenv("GUARDIAN_TOKEN_TTL_SECONDS", security.get("token_ttl_seconds", 900))),
                password_iterations=int(os.getenv("GUARDIAN_PASSWORD_ITERATIONS", security.get("password_iterations", 600_000))),
            )
        except (TypeError, ValueError) as exc:
            logger.exception("Invalid Guardian configuration")
            raise ConfigurationError("Configuration contains an invalid value") from exc

    @staticmethod
    def _parse_yaml(content: str) -> dict[str, Any]:
        """Parse the small mapping-only YAML subset used by platform settings.

        Production deployments can replace this with a full YAML adapter if advanced
        YAML features such as lists, anchors, or multiline values are required.
        """
        result: dict[str, Any] = {}
        current: dict[str, Any] | None = None
        for line in content.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if ":" not in stripped:
                raise ConfigurationError("Invalid YAML mapping entry")
            key, value = (part.strip() for part in stripped.split(":", 1))
            if not key:
                raise ConfigurationError("YAML key cannot be empty")
            if not value:
                current = {}
                result[key] = current
                continue
            if line[:1].isspace():
                if current is None:
                    raise ConfigurationError("Nested YAML value lacks a parent")
                current[key] = ConfigManager._coerce(value)
            else:
                result[key] = ConfigManager._coerce(value)
        return result

    @staticmethod
    def _coerce(value: str) -> str | int | float | bool:
        """Convert basic scalar YAML values while preserving ordinary strings."""
        unquoted = value.strip("\"'")
        if unquoted.lower() in {"true", "false"}:
            return unquoted.lower() == "true"
        try:
            return int(unquoted)
        except ValueError:
            try:
                return float(unquoted)
            except ValueError:
                return unquoted
