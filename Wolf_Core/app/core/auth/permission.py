"""
Wolf Platform
Guardian Core

Module: Permission

Description:
Defines permissions available within Guardian Platform.
"""

from enum import Enum


class Permission(Enum):
    """
    Available system permissions.
    """

    READ = "Read"

    WRITE = "Write"

    DELETE = "Delete"

    CONFIGURE_SYSTEM = "Configure System"

    MANAGE_USERS = "Manage Users"

    VIEW_LOGS = "View Logs"

    VIEW_HEALTH = "View Health"

    VIEW_DASHBOARD = "View Dashboard"

    START_SIMULATION = "Start Simulation"

    STOP_SIMULATION = "Stop Simulation"