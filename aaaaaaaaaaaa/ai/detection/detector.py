"""Swappable detector protocol for approved model adapters."""

from __future__ import annotations

from typing import Protocol

from guardian_platform.ai.models.detection import Detection, SensorObservation


class Detector(Protocol):
    """Contract implemented by approved detection-model adapters."""
    model_version: str

    def detect(self, observation: SensorObservation) -> Detection | None:
        """Return a candidate detection or None when evidence is insufficient."""
