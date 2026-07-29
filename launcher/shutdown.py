"""Public platform shutdown entry point used by CLI and signal adapters."""

from __future__ import annotations

from collections.abc import Iterable

from guardian_platform.launcher.models import ServiceStatus
from guardian_platform.launcher.service_manager import ServiceManager


def stop_platform(manager: ServiceManager, selected: Iterable[str] | None = None) -> tuple[ServiceStatus, ...]:
    """Stop services in safe reverse dependency order through the lifecycle manager."""
    return manager.stop_all(selected)
