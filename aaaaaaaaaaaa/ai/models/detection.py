"""Validated raw-observation and detection models for Guardian AI."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Mapping
from uuid import uuid4


def _confidence(value: float) -> float:
    """Validate and normalize a probability-like confidence value."""
    if not 0.0 <= value <= 1.0:
        raise ValueError("Confidence must be between 0 and 1")
    return value


@dataclass(frozen=True, slots=True)
class SensorObservation:
    """Time-stamped, bounded sensor evidence ready for fusion.

    Coordinates are WGS84 latitude/longitude degrees and altitude metres.  Any
    transport adapter must authenticate its source before constructing this model.
    """
    sensor_id: str
    sensor_type: str
    latitude: float
    longitude: float
    altitude_m: float
    confidence: float
    observed_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    metadata: Mapping[str, float | str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.sensor_id or len(self.sensor_id) > 128 or not self.sensor_type:
            raise ValueError("Sensor identity fields are required and bounded")
        if not -90 <= self.latitude <= 90 or not -180 <= self.longitude <= 180:
            raise ValueError("Coordinates are outside WGS84 bounds")
        if not -1_000 <= self.altitude_m <= 100_000:
            raise ValueError("Altitude is outside supported bounds")
        if len(self.metadata) > 32:
            raise ValueError("Observation metadata exceeds 32 fields")
        _confidence(self.confidence)


@dataclass(frozen=True, slots=True)
class Detection:
    """An object candidate produced by a detection engine."""
    detection_id: str
    source_ids: tuple[str, ...]
    latitude: float
    longitude: float
    altitude_m: float
    confidence: float
    detected_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    evidence: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.detection_id or not self.source_ids:
            raise ValueError("Detection ID and at least one source are required")
        if not -90 <= self.latitude <= 90 or not -180 <= self.longitude <= 180:
            raise ValueError("Detection coordinates are invalid")
        _confidence(self.confidence)

    @classmethod
    def from_observation(cls, observation: SensorObservation) -> "Detection":
        """Create a deterministic first-stage detection from fused evidence."""
        return cls(str(uuid4()), (observation.sensor_id,), observation.latitude, observation.longitude,
                   observation.altitude_m, observation.confidence, observation.observed_at,
                   (f"{observation.sensor_type} observation",))
