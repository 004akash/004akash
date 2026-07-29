"""Bounded in-memory multi-target tracker using conservative geographical association."""

from __future__ import annotations

from datetime import timedelta

from guardian_platform.ai.models.detection import Detection
from guardian_platform.ai.models.track import Track, TrackPoint
from guardian_platform.core.event_bus import EventBus
from guardian_platform.core.models import Event


class MultiTargetTracker:
    """Associates nearby detections within a short time window and publishes track updates."""
    def __init__(self, events: EventBus, association_degrees: float = 0.01, maximum_age_seconds: int = 120) -> None:
        self._events, self._distance, self._max_age, self._tracks = events, association_degrees, timedelta(seconds=maximum_age_seconds), {}

    def update(self, detection: Detection) -> Track:
        """Create or update the nearest eligible track for a detection."""
        point = TrackPoint(detection.latitude, detection.longitude, detection.altitude_m, detection.detected_at)
        selected = self._find_match(point)
        track = Track.create(point) if selected is None else selected.update(point)
        self._tracks[track.track_id] = track
        self._events.publish(Event("ai.track.updated", {"track_id": track.track_id,
            "speed_mps": track.speed_mps(), "heading_degrees": track.heading_degrees()}, source="guardian-ai"))
        return track

    def active_tracks(self) -> tuple[Track, ...]:
        """Return a snapshot of current tracks."""
        return tuple(self._tracks.values())

    def prune_expired(self, reference_time) -> tuple[str, ...]:
        """Delete stale tracks and return their IDs for downstream archival handling."""
        expired = tuple(track_id for track_id, track in self._tracks.items()
                        if reference_time - track.points[-1].observed_at > self._max_age)
        for track_id in expired:
            del self._tracks[track_id]
            self._events.publish(Event("ai.track.expired", {"track_id": track_id}, source="guardian-ai"))
        return expired

    def _find_match(self, point: TrackPoint) -> Track | None:
        candidates = [track for track in self._tracks.values() if point.observed_at - track.points[-1].observed_at <= self._max_age
            and abs(point.latitude - track.points[-1].latitude) <= self._distance
            and abs(point.longitude - track.points[-1].longitude) <= self._distance]
        return min(candidates, key=lambda track: abs(point.latitude - track.points[-1].latitude) + abs(point.longitude - track.points[-1].longitude), default=None)
