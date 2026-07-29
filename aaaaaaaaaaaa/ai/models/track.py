"""Multi-target tracking models and derived kinematics."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from math import atan2, cos, radians, sin, sqrt
from uuid import uuid4


@dataclass(frozen=True, slots=True)
class TrackPoint:
    """A geographically located track measurement."""
    latitude: float
    longitude: float
    altitude_m: float
    observed_at: datetime

    def __post_init__(self) -> None:
        if not -90 <= self.latitude <= 90 or not -180 <= self.longitude <= 180:
            raise ValueError("Track point coordinates are invalid")


@dataclass(frozen=True, slots=True)
class Track:
    """A bounded history of correlated object observations."""
    track_id: str
    points: tuple[TrackPoint, ...]
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    @classmethod
    def create(cls, point: TrackPoint) -> "Track":
        """Create a new track from its initial observation."""
        return cls(str(uuid4()), (point,))

    def update(self, point: TrackPoint, maximum_points: int = 1000) -> "Track":
        """Return an immutable updated track while bounding retained history."""
        if point.observed_at < self.points[-1].observed_at:
            raise ValueError("Track points must be time ordered")
        return Track(self.track_id, (*self.points, point)[-maximum_points:], self.created_at)

    def speed_mps(self) -> float:
        """Estimate ground speed between the latest two points."""
        if len(self.points) < 2:
            return 0.0
        prior, current = self.points[-2:]
        seconds = (current.observed_at - prior.observed_at).total_seconds()
        if seconds <= 0:
            return 0.0
        lat_delta, lon_delta = radians(current.latitude - prior.latitude), radians(current.longitude - prior.longitude)
        lat_mid = radians((current.latitude + prior.latitude) / 2)
        horizontal = 6_371_000 * sqrt(lat_delta ** 2 + (cos(lat_mid) * lon_delta) ** 2)
        return sqrt(horizontal ** 2 + (current.altitude_m - prior.altitude_m) ** 2) / seconds

    def heading_degrees(self) -> float | None:
        """Estimate heading clockwise from north, or None when insufficient history exists."""
        if len(self.points) < 2:
            return None
        prior, current = self.points[-2:]
        y = sin(radians(current.longitude - prior.longitude)) * cos(radians(current.latitude))
        x = cos(radians(prior.latitude)) * sin(radians(current.latitude)) - sin(radians(prior.latitude)) * cos(radians(current.latitude)) * cos(radians(current.longitude - prior.longitude))
        return (atan2(y, x) * 180 / 3.141592653589793 + 360) % 360

    def predict(self, seconds_ahead: float) -> TrackPoint:
        """Project a short, constant-velocity position for operator visualization only."""
        if not 0 <= seconds_ahead <= 300 or len(self.points) < 2:
            raise ValueError("Prediction requires two points and a 0-300 second horizon")
        previous, latest = self.points[-2:]
        elapsed = (latest.observed_at - previous.observed_at).total_seconds()
        if elapsed <= 0:
            raise ValueError("Track timing does not support prediction")
        factor = seconds_ahead / elapsed
        return TrackPoint(latest.latitude + (latest.latitude - previous.latitude) * factor,
                          latest.longitude + (latest.longitude - previous.longitude) * factor,
                          latest.altitude_m + (latest.altitude_m - previous.altitude_m) * factor,
                          latest.observed_at + timedelta(seconds=seconds_ahead))
