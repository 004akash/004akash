"""Plugin contracts used by sensor, AI, telemetry, and dashboard extensions."""

from __future__ import annotations

from typing import Protocol

from guardian_platform.core.models import TelemetryRecord


class TelemetryPlugin(Protocol):
    """Contract for external sources that produce Guardian telemetry."""
    name: str

    def poll(self) -> list[TelemetryRecord]:
        """Collect the latest records without changing platform state."""
