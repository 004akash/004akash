"""Append-only audit record abstraction for compliance-focused deployment adapters."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from threading import RLock


@dataclass(frozen=True, slots=True)
class AuditRecord:
    """A non-sensitive record of a security-relevant user or service action."""
    actor: str
    action: str
    outcome: str
    timestamp: datetime


class AuditService:
    """Reference append-only audit store; use immutable remote storage in production."""
    def __init__(self) -> None:
        self._records: list[AuditRecord] = []
        self._lock = RLock()

    def record(self, actor: str, action: str, outcome: str) -> AuditRecord:
        """Append and return an audit record after minimal input validation."""
        if not all(isinstance(part, str) and part for part in (actor, action, outcome)):
            raise ValueError("Audit fields must be non-empty strings")
        item = AuditRecord(actor, action, outcome, datetime.now(UTC))
        with self._lock:
            self._records.append(item)
        return item

    def list_records(self) -> tuple[AuditRecord, ...]:
        """Return a snapshot without exposing mutable internal state."""
        with self._lock:
            return tuple(self._records)
