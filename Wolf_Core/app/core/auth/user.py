"""
Wolf Platform
Wolf Core

Module: User

Description:
Represents a Wolf Platform user.
"""

from dataclasses import dataclass

from app.core.auth.role import Role


@dataclass
class User:
    """
    Represents a Wolf Platform user.
    """

    user_id: int

    username: str

    full_name: str

    email: str

    password: str

    role: Role

    is_active: bool = True