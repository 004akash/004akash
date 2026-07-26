"""
Wolf Platform
Wolf Core

Module: System Status

Description:
Represents the overall health status of the Wolf Platform.
"""

from dataclasses import dataclass


@dataclass
class SystemStatus:
    """
    Represents the current system health.
    """

    system_name: str

    status: str

    uptime: str

    cpu_usage: float

    memory_usage: float

    disk_usage: float