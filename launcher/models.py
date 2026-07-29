"""Immutable launcher contracts and service lifecycle state definitions."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
import re

_SERVICE_NAME = re.compile(r"^[a-z][a-z0-9_-]{0,62}$")


class ServiceState(str, Enum):
    """Permitted states for a service controlled by Guardian Launcher."""
    REGISTERED = "registered"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    STOPPED = "stopped"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class ServiceDefinition:
    """Validated service metadata, including its direct startup dependencies.

    Names are intentionally restricted so they remain safe as metric labels,
    log fields, and configuration keys. Dependencies name registered services;
    they are resolved by `ServiceRegistry`, never dynamically imported.
    """
    name: str
    dependencies: tuple[str, ...] = ()
    critical: bool = True
    description: str = ""

    def __post_init__(self) -> None:
        if not _SERVICE_NAME.fullmatch(self.name):
            raise ValueError("Service name must be 1-63 lowercase alphanumeric, hyphen, or underscore characters")
        if len(self.dependencies) > 32 or len(set(self.dependencies)) != len(self.dependencies):
            raise ValueError("Dependencies must be unique and contain at most 32 services")
        if self.name in self.dependencies or any(not _SERVICE_NAME.fullmatch(item) for item in self.dependencies):
            raise ValueError("Dependencies contain an invalid service name or self-reference")
        if len(self.description) > 500:
            raise ValueError("Service description exceeds 500 characters")


@dataclass(frozen=True, slots=True)
class ServiceStatus:
    """Snapshot of one service lifecycle state; errors exclude traceback/secrets."""
    name: str
    state: ServiceState
    changed_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    error: str | None = None

    def __post_init__(self) -> None:
        if self.error is not None and len(self.error) > 500:
            raise ValueError("Service error summary exceeds 500 characters")
