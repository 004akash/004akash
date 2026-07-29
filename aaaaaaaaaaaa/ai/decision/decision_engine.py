"""Recommendation generation that cannot control hardware or issue irreversible actions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from guardian_platform.ai.models.threat import ThreatAssessment, ThreatLevel


class Recommendation(str, Enum):
    """Permitted informational recommendations for an operator."""
    CONTINUE_MONITORING = "continue_monitoring"
    VERIFY_WITH_ADDITIONAL_SENSORS = "verify_with_additional_sensors"
    TRACK_TARGET = "track_target"
    RAISE_ALERT = "raise_alert"
    ARCHIVE_EVENT = "archive_event"


@dataclass(frozen=True, slots=True)
class DecisionSupport:
    """A non-binding recommendation with reviewed risk context."""
    track_id: str
    recommendation: Recommendation
    reason: str
    requires_operator_confirmation: bool = True


class DecisionSupportEngine:
    """Maps risk levels to informational recommendations only."""
    def recommend(self, assessment: ThreatAssessment) -> DecisionSupport:
        """Generate a single operator-confirmed recommendation from risk level."""
        mapping = {
            ThreatLevel.LOW: (Recommendation.ARCHIVE_EVENT, "Low policy score; retain evidence for review"),
            ThreatLevel.MEDIUM: (Recommendation.CONTINUE_MONITORING, "Continue observation while collecting evidence"),
            ThreatLevel.HIGH: (Recommendation.VERIFY_WITH_ADDITIONAL_SENSORS, "Corroborate risk assessment using independent sensors"),
            ThreatLevel.CRITICAL: (Recommendation.RAISE_ALERT, "Prompt operator review of critical policy score"),
        }
        action, reason = mapping[assessment.level]
        return DecisionSupport(assessment.track_id, action, reason)
