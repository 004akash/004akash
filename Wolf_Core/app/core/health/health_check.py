"""
Wolf Platform
Wolf Core

Module: Health Check

Description:
Represents an individual health check result.
"""

from dataclasses import dataclass


@dataclass
class HealthCheck:
    """
    Represents the health of a single component.
    """

    component: str

    status: str

    message: str