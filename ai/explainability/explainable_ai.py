"""Builds concise, non-sensitive explanations from traceable AI evidence."""

from __future__ import annotations

from dataclasses import dataclass

from guardian_platform.ai.models.classification import Classification
from guardian_platform.ai.models.detection import Detection
from guardian_platform.ai.models.threat import ThreatAssessment


@dataclass(frozen=True, slots=True)
class Explanation:
    """Human-readable conclusion, confidence, and source-derived evidence labels."""
    subject_id: str
    conclusion: str
    confidence: float
    evidence: tuple[str, ...]
    model_version: str


class ExplainableAI:
    """Produces rationale without exposing raw identifiers, secrets, or model internals."""
    def explain(self, detection: Detection, classification: Classification, threat: ThreatAssessment) -> Explanation:
        """Compose a compact explanation tied to immutable output identifiers."""
        if classification.detection_id != detection.detection_id:
            raise ValueError("Explanation evidence does not share a detection identity")
        evidence = (*detection.evidence[:8], *classification.rationale[:8], *threat.factors[:8])
        return Explanation(threat.track_id, f"Classified as {classification.object_class.value}; risk={threat.level.value}",
                           classification.confidence, tuple(dict.fromkeys(evidence)), classification.model_version)
