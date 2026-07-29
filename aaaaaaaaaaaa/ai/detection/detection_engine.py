"""Detection orchestration with confidence thresholding and event publication."""

from __future__ import annotations

import logging

from guardian_platform.ai.detection.detector import Detector
from guardian_platform.ai.models.detection import Detection, SensorObservation
from guardian_platform.core.event_bus import EventBus
from guardian_platform.core.models import Event

logger = logging.getLogger(__name__)


class BaselineDetector:
    """Conservative reference detector; replace with a verified model adapter."""
    model_version = "baseline-observation-v1"

    def __init__(self, minimum_altitude_m: float = 2.0) -> None:
        self._minimum_altitude_m = minimum_altitude_m

    def detect(self, observation: SensorObservation) -> Detection | None:
        """Produce a candidate from validated upstream sensor evidence."""
        if observation.altitude_m < self._minimum_altitude_m or observation.metadata.get("ground_object") == "true":
            return None
        return Detection.from_observation(observation)


class DetectionEngine:
    """Runs a detector while filtering low-confidence candidates before downstream use."""
    def __init__(self, detector: Detector, events: EventBus, minimum_confidence: float = 0.50) -> None:
        if not 0 <= minimum_confidence <= 1:
            raise ValueError("Minimum confidence must be between 0 and 1")
        self._detector, self._events, self._minimum_confidence = detector, events, minimum_confidence

    def process(self, observation: SensorObservation) -> Detection | None:
        """Detect and publish a non-sensitive summary when policy accepts evidence."""
        try:
            detection = self._detector.detect(observation)
            if detection is None or detection.confidence < self._minimum_confidence:
                return None
            self._events.publish(Event("ai.detection.created", {"detection_id": detection.detection_id,
                "confidence": detection.confidence, "model_version": self._detector.model_version}, source="guardian-ai"))
            return detection
        except (ValueError, TypeError):
            logger.exception("Detection processing rejected malformed sensor evidence")
            raise
