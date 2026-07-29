"""Local host and application health checks."""

from __future__ import annotations

import logging

import shutil
import os
from pathlib import Path

from guardian_platform.core.models import SystemStatus

logger = logging.getLogger(__name__)


class HealthManager:
    """Reports host resource health against configurable safe thresholds."""

    def __init__(self, resource_threshold_percent: float = 95.0) -> None:
        self._threshold = resource_threshold_percent

    def get_status(self) -> SystemStatus:
        """Collect current CPU, memory, and disk utilization safely."""
        try:
            cpu = self._cpu_percent()
            memory = self._memory_percent()
            disk = shutil.disk_usage(Path.cwd().anchor).used / shutil.disk_usage(Path.cwd().anchor).total * 100
            healthy = max(cpu, memory, disk) < self._threshold
            return SystemStatus(healthy, cpu, memory, disk)
        except Exception as exc:
            logger.exception("Health check failed")
            return SystemStatus(False, 0.0, 0.0, 0.0, details={"error": str(exc)})

    @staticmethod
    def _cpu_percent() -> float:
        """Return a portable best-effort CPU value without external dependencies."""
        try:
            load = os.getloadavg()[0]
            return min(100.0, load / (os.cpu_count() or 1) * 100)
        except (AttributeError, OSError):
            return 0.0

    @staticmethod
    def _memory_percent() -> float:
        """Read Linux memory metrics where available, otherwise return unknown as zero."""
        try:
            values = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
            total = float(values["MemTotal"].split()[0])
            available = float(values["MemAvailable"].split()[0])
            return (1 - available / total) * 100
        except (OSError, KeyError, ValueError):
            return 0.0
