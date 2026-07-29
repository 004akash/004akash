"""Public platform startup entry point used by CLI and deployment adapters."""

from __future__ import annotations

from collections.abc import Iterable

from guardian_platform.launcher.models import ServiceStatus
from guardian_platform.launcher.service_manager import ServiceManager


def start_platform(manager: ServiceManager, selected: Iterable[str] | None = None) -> tuple[ServiceStatus, ...]:
    """Start a dependency-complete service set through the lifecycle manager."""
    return manager.start_all(selected)
