"""
Wolf Platform
Wolf Core

Module: Role

Description:
Defines user roles within Wolf Platform.
"""

from enum import Enum


class Role(Enum):
    """
    Available user roles.
    """

    ADMINISTRATOR = "Administrator"

    ENGINEER = "Engineer"

    OPERATOR = "Operator"

    VIEWER = "Viewer"

    GUEST = "Guest"