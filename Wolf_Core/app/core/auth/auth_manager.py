"""
Wolf Platform
Wolf Core

Module: Authentication Manager

Description:
Manages user authentication.
"""

from app.core.auth.user import User
from app.core.auth.role import Role


class AuthenticationManager:
    """
    Manages Wolf Platform users.
    """

    def __init__(self):

        self.users = {}

        self._create_default_admin()

    def _create_default_admin(self):

        admin = User(
            user_id=1,
            username="admin",
            full_name="System Administrator",
            email="admin@Wolf.local",
            password="admin123",
            role=Role.ADMINISTRATOR,
        )

        self.users[admin.username] = admin

    def authenticate(self, username: str, password: str):

        user = self.users.get(username)

        if user is None:
            return None

        if not user.is_active:
            return None

        if user.password != password:
            return None

        return user

    def get_user(self, username: str):

        return self.users.get(username)

    def add_user(self, user: User):

        self.users[user.username] = user