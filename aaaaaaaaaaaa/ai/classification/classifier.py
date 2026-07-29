"""Swappable classification protocol for model-governed inference adapters."""

from __future__ import annotations

from typing import Protocol

from guardian_platform.ai.models.classification import Classification
from guardian_platform.ai.models.detection import Detection


class Classifier(Protocol):
    """Contract for an approved multi-class classification implementation."""
    model_version: str

    def classify(self, detection: Detection) -> Classification:
        """Classify a detection with a traceable model version and rationale."""
