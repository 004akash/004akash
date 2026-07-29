"""Framework-neutral API request guard enforcing authentication and input bounds."""

from __future__ import annotations

from dataclasses import dataclass

from guardian_platform.core.auth import AuthManager, User


@dataclass(frozen=True, slots=True)
class ApiRequest:
    """Minimal validated request representation for transport adapters."""
    token: str
    permission: str
    body: dict[str, object]


class ApiGateway:
    """Authorizes API operations before routing them to a subsystem service."""
    def __init__(self, auth: AuthManager, max_body_fields: int = 100) -> None:
        self._auth, self._max_body_fields = auth, max_body_fields

    def authenticate(self, request: ApiRequest) -> User:
        """Validate request shape and return only a permission-authorized identity."""
        if not request.permission or len(request.body) > self._max_body_fields:
            raise ValueError("Invalid request")
        return self._auth.authorize(request.token, request.permission)
