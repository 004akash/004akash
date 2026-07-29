"""Composition root that exposes shared Guardian Core services."""

from __future__ import annotations

from pathlib import Path

from guardian_platform.core.auth import AuthManager
from guardian_platform.core.config import ConfigManager, Settings
from guardian_platform.core.event_bus import EventBus
from guardian_platform.core.health import HealthManager
from guardian_platform.core.telemetry import TelemetryManager
from guardian_platform.core.logging_service import configure_logging


class GuardianCore:
    """Central integration boundary for all Guardian subsystem services."""

    def __init__(self, settings: Settings) -> None:
        configure_logging(settings.logging_level, settings.logging_directory)
        self.settings = settings
        self.events = EventBus()
        self.telemetry = TelemetryManager(self.events, settings.telemetry_retention_limit)
        self.health = HealthManager()
        self.auth = (AuthManager(settings.jwt_secret, self.events, settings.token_ttl_seconds, settings.password_iterations)
                     if settings.jwt_secret else None)

    @classmethod
    def from_default_config(cls) -> "GuardianCore":
        """Build Core from the repository's default configuration file."""
        config_path = Path(__file__).parents[3] / "config" / "default.yaml"
        return cls(ConfigManager.load(config_path))
