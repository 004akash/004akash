"""Transparent risk assessment models for operator decision support."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ThreatLevel(str, Enum):
    """Ordered non-actionable risk levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass(frozen=True, slots=True)
class ThreatAssessment:
    """Policy-based risk result with inspectable evidence factors."""
    track_id: str
    level: ThreatLevel
    score: float
    factors: tuple[str, ...]

    def __post_init__(self) -> None:
        if not self.track_id or not 0 <= self.score <= 1:
            raise ValueError("Threat assessment identity or score is invalid")
