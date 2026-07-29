"""Policy-based threat scoring without autonomous response authority."""

from __future__ import annotations

from dataclasses import dataclass

from guardian_platform.ai.behaviour.behaviour_engine import BehaviourReport
from guardian_platform.ai.models.classification import Classification, ObjectClass
from guardian_platform.ai.models.threat import ThreatAssessment, ThreatLevel
from guardian_platform.ai.models.track import Track


@dataclass(frozen=True, slots=True)
class ThreatPolicy:
    """Deployment-reviewed thresholds for non-actionable operational risk scoring."""
    protected_zone_radius_m: float = 2_000.0
    high_score: float = 0.65
    critical_score: float = 0.85


class ThreatEngine:
    """Calculates a traceable score from classification, kinematics, and policy context."""
    def __init__(self, policy: ThreatPolicy = ThreatPolicy()) -> None:
        if not 0 < policy.high_score < policy.critical_score <= 1:
            raise ValueError("Threat policy thresholds are invalid")
        self._policy = policy

    def assess(self, track: Track, classification: Classification, behaviour: BehaviourReport,
               distance_to_protected_zone_m: float) -> ThreatAssessment:
        """Return an explainable risk level; operator review remains required."""
        if classification.detection_id == "" or distance_to_protected_zone_m < 0:
            raise ValueError("Threat input is invalid")
        factors: list[str] = [f"classification={classification.object_class.value}", f"confidence={classification.confidence:.2f}"]
        score = classification.confidence * 0.25
        if classification.object_class in {ObjectClass.COMMERCIAL_DRONE, ObjectClass.CONSUMER_DRONE, ObjectClass.FIXED_WING_UAV, ObjectClass.UNKNOWN}:
            score += 0.25
            factors.append("object class policy factor")
        if distance_to_protected_zone_m <= self._policy.protected_zone_radius_m:
            score += 0.30 * (1 - distance_to_protected_zone_m / self._policy.protected_zone_radius_m)
            factors.append("protected-zone proximity")
        if behaviour.abnormal_movement_detected:
            score += 0.20
            factors.append("abnormal movement")
        speed = track.speed_mps()
        if speed >= 40:
            score += 0.10
            factors.append(f"high speed={speed:.1f}mps")
        heading = track.heading_degrees()
        if heading is not None:
            factors.append(f"heading={heading:.0f}deg")
        score = min(1.0, score)
        level = ThreatLevel.CRITICAL if score >= self._policy.critical_score else ThreatLevel.HIGH if score >= self._policy.high_score else ThreatLevel.MEDIUM if score >= 0.35 else ThreatLevel.LOW
        return ThreatAssessment(track.track_id, level, score, tuple(factors))
