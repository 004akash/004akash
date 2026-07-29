"""Privacy-conscious aggregate telemetry statistics."""

from __future__ import annotations

from dataclasses import dataclass
from numbers import Real

from guardian_platform.core.telemetry import TelemetryManager


@dataclass(frozen=True, slots=True)
class NumericSummary:
    """Aggregate numeric statistic without exposing raw telemetry values."""
    source_id: str
    key: str
    count: int
    minimum: float
    maximum: float
    average: float


class AnalyticsService:
    """Provides narrow aggregate summaries for authorized analytics consumers."""
    def __init__(self, telemetry: TelemetryManager) -> None:
        self._telemetry = telemetry

    def summarize(self, source_id: str, key: str) -> NumericSummary:
        """Compute a numeric summary and reject missing or nonnumeric fields."""
        values = [record.values[key] for record in self._telemetry.history(source_id) if isinstance(record.values.get(key), Real)]
        if not values:
            raise ValueError("No numeric values available")
        numeric = [float(value) for value in values]
        return NumericSummary(source_id, key, len(numeric), min(numeric), max(numeric), sum(numeric) / len(numeric))
