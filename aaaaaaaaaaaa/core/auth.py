"""Authentication, signed access tokens, sessions, and role-based authorization.

This module deliberately has no default user, bypass token, debug override, or
backdoor. Authentication is unavailable until an operator creates users and
supplies a high-entropy `GUARDIAN_JWT_SECRET` deployment secret.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from threading import RLock
from typing import Final

from guardian_platform.core.event_bus import EventBus
from guardian_platform.core.models import Event, Severity

logger = logging.getLogger(__name__)
_HASH_NAME: Final = "sha256"


class AuthenticationError(PermissionError):
    """Raised for failed credentials, invalid tokens, or expired sessions."""


class AuthorizationError(PermissionError):
    """Raised when an authenticated user lacks the required permission."""


@dataclass(frozen=True, slots=True)
class Role:
    """A named collection of explicitly granted permissions."""
    name: str
    permissions: frozenset[str]


@dataclass(frozen=True, slots=True)
class User:
    """Non-secret user identity and authorization state."""
    username: str
    role: Role
    password_hash: str
    enabled: bool = True


class PasswordHasher:
    """PBKDF2 password storage using per-password random salts."""

    def __init__(self, iterations: int = 600_000) -> None:
        if iterations < 310_000:
            raise ValueError("Password iterations must be at least 310000")
        self._iterations = iterations

    def hash(self, password: str) -> str:
        """Produce a self-describing salted password hash."""
        self._validate_password(password)
        salt = secrets.token_bytes(16)
        digest = hashlib.pbkdf2_hmac(_HASH_NAME, password.encode(), salt, self._iterations)
        return f"pbkdf2_{_HASH_NAME}${self._iterations}${salt.hex()}${digest.hex()}"

    def verify(self, password: str, encoded: str) -> bool:
        """Constant-time verify a candidate password against stored data."""
        try:
            scheme, raw_iterations, raw_salt, raw_digest = encoded.split("$")
            if scheme != f"pbkdf2_{_HASH_NAME}":
                return False
            expected = hashlib.pbkdf2_hmac(_HASH_NAME, password.encode(), bytes.fromhex(raw_salt), int(raw_iterations))
            return hmac.compare_digest(expected.hex(), raw_digest)
        except (TypeError, ValueError):
            return False

    @staticmethod
    def _validate_password(password: str) -> None:
        if len(password) < 12:
            raise ValueError("Password must contain at least 12 characters")


class AuthManager:
    """In-memory reference identity provider; replace storage with a hardened DB adapter."""

    def __init__(self, secret: str, events: EventBus, token_ttl_seconds: int = 900, password_iterations: int = 600_000) -> None:
        if len(secret) < 32:
            raise ValueError("JWT secret must be at least 32 characters; set GUARDIAN_JWT_SECRET")
        if not 60 <= token_ttl_seconds <= 3600:
            raise ValueError("Token TTL must be between 60 and 3600 seconds")
        self._secret, self._events, self._ttl = secret.encode(), events, token_ttl_seconds
        self._hasher, self._users, self._revoked, self._lock = PasswordHasher(password_iterations), {}, set(), RLock()

    def create_user(self, username: str, password: str, role: Role) -> User:
        """Create a user without ever storing the supplied plaintext password."""
        if not username or len(username) > 128 or not username.replace("_", "").replace("-", "").isalnum():
            raise ValueError("Username must be 1-128 alphanumeric, hyphen, or underscore characters")
        with self._lock:
            if username in self._users:
                raise ValueError("Username already exists")
            user = User(username, role, self._hasher.hash(password))
            self._users[username] = user
        self._audit("auth.user_created", username)
        return user

    def login(self, username: str, password: str) -> str:
        """Verify credentials and return a short-lived signed token."""
        with self._lock:
            user = self._users.get(username)
        if user is None or not user.enabled or not self._hasher.verify(password, user.password_hash):
            self._audit("auth.login_failed", username, Severity.WARNING)
            raise AuthenticationError("Invalid credentials")
        token = self._issue(user)
        self._audit("auth.login_succeeded", username)
        return token

    def logout(self, token: str) -> None:
        """Revoke an active token by its unique identifier."""
        payload = self._decode(token)
        with self._lock:
            self._revoked.add(payload["jti"])
        self._audit("auth.logout", str(payload["sub"]))

    def authorize(self, token: str, permission: str) -> User:
        """Return the authenticated user if the requested permission is granted."""
        payload = self._decode(token)
        with self._lock:
            user = self._users.get(str(payload["sub"]))
            revoked = payload["jti"] in self._revoked
        if user is None or not user.enabled or revoked:
            raise AuthenticationError("Session is no longer valid")
        if permission not in user.role.permissions:
            self._audit("auth.authorization_denied", user.username, Severity.WARNING)
            raise AuthorizationError("Permission denied")
        return user

    def _issue(self, user: User) -> str:
        now = datetime.now(UTC)
        claims = {"sub": user.username, "role": user.role.name, "iat": int(now.timestamp()),
                  "exp": int((now + timedelta(seconds=self._ttl)).timestamp()), "jti": secrets.token_urlsafe(24)}
        body = self._b64(json.dumps(claims, separators=(",", ":")).encode())
        signature = self._b64(hmac.new(self._secret, body.encode(), hashlib.sha256).digest())
        return f"v1.{body}.{signature}"

    def _decode(self, token: str) -> dict[str, object]:
        try:
            version, body, signature = token.split(".")
            expected = self._b64(hmac.new(self._secret, body.encode(), hashlib.sha256).digest())
            if version != "v1" or not hmac.compare_digest(signature, expected):
                raise AuthenticationError("Invalid token")
            claims = json.loads(self._unb64(body))
            if not isinstance(claims, dict) or int(claims["exp"]) <= int(datetime.now(UTC).timestamp()):
                raise AuthenticationError("Token has expired")
            if not isinstance(claims.get("sub"), str) or not isinstance(claims.get("jti"), str):
                raise AuthenticationError("Malformed token")
            return claims
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            raise AuthenticationError("Invalid token") from exc

    def _audit(self, topic: str, username: str, severity: Severity = Severity.INFO) -> None:
        self._events.publish(Event(topic, {"username": username}, severity=severity, source="auth"))

    @staticmethod
    def _b64(raw: bytes) -> str:
        return base64.urlsafe_b64encode(raw).decode().rstrip("=")

    @staticmethod
    def _unb64(raw: str) -> bytes:
        return base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4))
