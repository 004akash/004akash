"""Object classification contracts with traceable model identity."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ObjectClass(str, Enum):
    """Approved non-actionable object classes."""
    COMMERCIAL_DRONE = "commercial_drone"
    CONSUMER_DRONE = "consumer_drone"
    FIXED_WING_UAV = "fixed_wing_uav"
    HELICOPTER = "helicopter"
    AIRCRAFT = "aircraft"
    BIRD = "bird"
    BALLOON = "balloon"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class Classification:
    """A model-versioned classification of a detection."""
    detection_id: str
    object_class: ObjectClass
    confidence: float
    model_version: str
    rationale: tuple[str, ...]

    def __post_init__(self) -> None:
        if not self.detection_id or not self.model_version or not 0 <= self.confidence <= 1:
            raise ValueError("Classification contains invalid identity, version, or confidence")
        if len(self.rationale) > 16:
            raise ValueError("Classification rationale exceeds 16 entries")
