"""Secret-provider interfaces that keep credentials outside application code."""

from __future__ import annotations

import os
from typing import Protocol


class SecretProvider(Protocol):
    """Abstract provider for a managed secret store or environment vault."""
    def get(self, name: str) -> str: """Retrieve a non-empty secret by name."""


class EnvironmentSecretProvider:
    """Development provider; production should use a managed vault adapter."""
    def get(self, name: str) -> str:
        """Read a secret without logging its value."""
        value = os.getenv(name)
        if not value:
            raise KeyError(f"Required secret is not configured: {name}")
        return value
