"""Transparent, bounded movement-pattern analysis."""

from __future__ import annotations

from dataclasses import dataclass

from guardian_platform.ai.models.track import Track


@dataclass(frozen=True, slots=True)
class BehaviourReport:
    """Observed movement characteristics with human-reviewable evidence."""
    track_id: str
    hover_detected: bool
    rapid_acceleration_detected: bool
    circular_flight_detected: bool
    restricted_zone_approach_detected: bool
    abnormal_movement_detected: bool
    evidence: tuple[str, ...]


class BehaviourEngine:
    """Analyzes track kinematics; does not issue commands or make final decisions."""
    def __init__(self, hover_speed_mps: float = 1.0, rapid_speed_mps: float = 40.0) -> None:
        self._hover_speed, self._rapid_speed = hover_speed_mps, rapid_speed_mps

    def analyze(self, track: Track, distance_to_protected_zone_m: float | None = None,
                protected_zone_radius_m: float = 2_000.0) -> BehaviourReport:
        """Create a transparent report from a track's latest derived speed."""
        speed = track.speed_mps()
        hover = len(track.points) >= 3 and speed <= self._hover_speed
        rapid = speed >= self._rapid_speed
        headings = [self._segment_heading(track.points[index - 1], track.points[index]) for index in range(1, len(track.points))]
        circular = len(headings) >= 3 and max(headings) - min(headings) >= 90
        approach = distance_to_protected_zone_m is not None and distance_to_protected_zone_m <= protected_zone_radius_m
        abnormal = rapid or circular or approach
        evidence = tuple(label for label, present in (("low terminal speed", hover),
            ("high terminal speed", rapid), ("repeated heading change", circular),
            ("protected-zone proximity", approach), ("kinematic threshold exceeded", abnormal)) if present)
        return BehaviourReport(track.track_id, hover, rapid, circular, approach, abnormal, evidence)

    @staticmethod
    def _segment_heading(first, second) -> float:
        """Use the track's local heading calculation for a two-point segment."""
        from guardian_platform.ai.models.track import Track
        return Track("segment", (first, second)).heading_degrees() or 0.0

    def detect_swarm(self, tracks: tuple[Track, ...], proximity_degrees: float = 0.01) -> tuple[tuple[str, ...], ...]:
        """Return groups of three or more tracks that are geographically close.

        This is an alerting cue only; it does not classify intent or authorize any action.
        """
        groups: list[tuple[str, ...]] = []
        for anchor in tracks:
            members = tuple(candidate.track_id for candidate in tracks
                if abs(candidate.points[-1].latitude - anchor.points[-1].latitude) <= proximity_degrees
                and abs(candidate.points[-1].longitude - anchor.points[-1].longitude) <= proximity_degrees)
            if len(members) >= 3 and members not in groups:
                groups.append(members)
        return tuple(groups)
