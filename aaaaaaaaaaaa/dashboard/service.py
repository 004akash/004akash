"""Read-only dashboard projections sourced from Guardian Core events."""

from __future__ import annotations

from dataclasses import dataclass

from guardian_platform.core.event_bus import EventBus
from guardian_platform.core.models import Event, Severity


@dataclass(frozen=True, slots=True)
class Alert:
    """Sanitized operator alert projected from a platform event."""
    event_id: str
    severity: Severity
    summary: str


class DashboardService:
    """Maintains a bounded alert view without direct access to sensitive services."""
    def __init__(self, events: EventBus, maximum_alerts: int = 500) -> None:
        self._alerts: list[Alert] = []
        self._maximum_alerts = maximum_alerts
        events.subscribe("*", self._on_event)

    def _on_event(self, event: Event) -> None:
        if event.severity is Severity.INFO:
            return
        summary = f"{event.source}: {event.topic}"
        self._alerts = ([*self._alerts, Alert(event.event_id, event.severity, summary)])[-self._maximum_alerts:]

    def alerts(self) -> tuple[Alert, ...]:
        """Return a snapshot suitable for authorized dashboard queries."""
        return tuple(self._alerts)
