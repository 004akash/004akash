"""File integrity checks used for approved configuration and artifact verification."""

from __future__ import annotations

import hashlib
import hmac
from pathlib import Path


class IntegrityError(ValueError):
    """Raised when content does not match its approved digest."""


class IntegrityService:
    """Computes and verifies SHA-256 checksums in bounded chunks."""
    @staticmethod
    def checksum(path: str | Path) -> str:
        """Return a SHA-256 digest for a regular file."""
        target = Path(path)
        if not target.is_file():
            raise FileNotFoundError("Integrity target must be a file")
        digest = hashlib.sha256()
        with target.open("rb") as source:
            for chunk in iter(lambda: source.read(65_536), b""):
                digest.update(chunk)
        return digest.hexdigest()

    @classmethod
    def verify(cls, path: str | Path, expected_digest: str) -> None:
        """Raise if an artifact differs from the externally approved digest."""
        if len(expected_digest) != 64 or any(char not in "0123456789abcdef" for char in expected_digest.lower()):
            raise ValueError("Expected digest must be a SHA-256 hex value")
        if not hmac.compare_digest(cls.checksum(path), expected_digest.lower()):
            raise IntegrityError("Artifact integrity check failed")
