"""Typed data models shared across Guardian Platform services."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any
from uuid import uuid4


class Severity(str, Enum):
    """Severity levels for platform events and alerts."""

    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass(frozen=True, slots=True)
class Event:
    """An immutable event transmitted through Guardian Core."""

    topic: str
    payload: dict[str, Any]
    severity: Severity = Severity.INFO
    source: str = "unknown"
    event_id: str = field(default_factory=lambda: str(uuid4()))
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True, slots=True)
class TelemetryRecord:
    """Time-stamped telemetry received from a source system."""

    source_id: str
    values: dict[str, Any]
    timestamp: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True, slots=True)
class SystemStatus:
    """A snapshot of application and host health."""

    healthy: bool
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    checked_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    details: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert the status to JSON-ready values."""
        return {"healthy": self.healthy, "cpu_percent": self.cpu_percent,
                "memory_percent": self.memory_percent, "disk_percent": self.disk_percent,
                "checked_at": self.checked_at.isoformat(), "details": self.details}
