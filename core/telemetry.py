"""Telemetry collection, querying, and bounded in-memory retention."""

from __future__ import annotations

import logging
from collections import defaultdict, deque
from threading import RLock

from guardian_platform.core.event_bus import EventBus
from guardian_platform.core.models import Event, TelemetryRecord

logger = logging.getLogger(__name__)


class TelemetryManager:
    """Stores telemetry and emits an event for every accepted record."""

    def __init__(self, event_bus: EventBus, retention_limit: int = 10_000) -> None:
        if retention_limit < 1:
            raise ValueError("retention_limit must be positive")
        self._event_bus = event_bus
        self._records: dict[str, deque[TelemetryRecord]] = defaultdict(lambda: deque(maxlen=retention_limit))
        self._lock = RLock()

    def receive(self, record: TelemetryRecord) -> None:
        """Persist and announce one telemetry record."""
        try:
            with self._lock:
                self._records[record.source_id].append(record)
            self._event_bus.publish(Event("telemetry.received", {"source_id": record.source_id, "values": record.values}, source="telemetry"))
        except Exception:
            logger.exception("Failed accepting telemetry from %s", record.source_id)
            raise

    def history(self, source_id: str) -> list[TelemetryRecord]:
        """Return a stable copy of retained telemetry for one source."""
        with self._lock:
            return list(self._records[source_id])
