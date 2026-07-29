"""Classification orchestration with model-version consistency enforcement."""

from __future__ import annotations

from guardian_platform.ai.classification.classifier import Classifier
from guardian_platform.ai.models.classification import Classification, ObjectClass
from guardian_platform.ai.models.detection import Detection
from guardian_platform.core.event_bus import EventBus
from guardian_platform.core.models import Event


class RuleClassifier:
    """Transparent baseline classifier intended for test and integration environments."""
    model_version = "rules-v1"

    def classify(self, detection: Detection) -> Classification:
        """Return Unknown absent a verified, domain-specific trained model."""
        return Classification(detection.detection_id, ObjectClass.UNKNOWN, detection.confidence,
                              self.model_version, ("No approved specialized model configured",))


class ClassificationEngine:
    """Publishes only validated, traceable classification summaries through Core."""
    def __init__(self, classifier: Classifier, events: EventBus) -> None:
        self._classifier, self._events = classifier, events

    def process(self, detection: Detection) -> Classification:
        """Classify a detection and reject inconsistent model provenance."""
        result = self._classifier.classify(detection)
        if result.detection_id != detection.detection_id or result.model_version != self._classifier.model_version:
            raise ValueError("Classifier output failed provenance validation")
        self._events.publish(Event("ai.classification.created", {"detection_id": result.detection_id,
            "class": result.object_class.value, "confidence": result.confidence,
            "model_version": result.model_version}, source="guardian-ai"))
        return result
