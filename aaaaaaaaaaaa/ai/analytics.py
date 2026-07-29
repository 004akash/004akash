"""Aggregate AI outcome analytics without retaining raw sensitive sensor evidence."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from guardian_platform.ai.models.classification import Classification
from guardian_platform.ai.models.threat import ThreatAssessment


@dataclass(frozen=True, slots=True)
class AIAnalyticsSnapshot:
    """Counts by classification and threat level for authorized reporting."""
    classifications: dict[str, int]
    threats: dict[str, int]


class AIAnalytics:
    """Maintains aggregate only statistics for model and trend evaluation."""
    def __init__(self) -> None:
        self._classes: Counter[str] = Counter()
        self._threats: Counter[str] = Counter()

    def record_classification(self, result: Classification) -> None:
        """Record one classification category, not raw detection contents."""
        self._classes[result.object_class.value] += 1

    def record_threat(self, result: ThreatAssessment) -> None:
        """Record one threat category, not raw evidence values."""
        self._threats[result.level.value] += 1

    def snapshot(self) -> AIAnalyticsSnapshot:
        """Return copies of aggregate counters."""
        return AIAnalyticsSnapshot(dict(self._classes), dict(self._threats))
