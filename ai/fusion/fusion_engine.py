"""Time-bounded, conservative multi-sensor observation fusion."""

from __future__ import annotations

from datetime import timedelta

from guardian_platform.ai.models.detection import SensorObservation


class FusionEngine:
    """Associates nearby, temporally aligned observations without hiding sources."""
    def __init__(self, maximum_skew_seconds: float = 5.0, association_degrees: float = 0.01) -> None:
        self._maximum_skew, self._association = timedelta(seconds=maximum_skew_seconds), association_degrees

    def fuse(self, observations: list[SensorObservation]) -> SensorObservation:
        """Fuse a correlated group using confidence-weighted coordinates and evidence IDs."""
        if not 1 <= len(observations) <= 16:
            raise ValueError("Fusion requires 1-16 observations")
        anchor = observations[0]
        for item in observations[1:]:
            if abs(item.observed_at - anchor.observed_at) > self._maximum_skew:
                raise ValueError("Observations are not time synchronized")
            if abs(item.latitude - anchor.latitude) > self._association or abs(item.longitude - anchor.longitude) > self._association:
                raise ValueError("Observations are not spatially associated")
        total = sum(item.confidence for item in observations)
        weights = [item.confidence / total for item in observations] if total else [1 / len(observations)] * len(observations)
        return SensorObservation("fused:" + ",".join(sorted(item.sensor_id for item in observations)), "fused",
            sum(item.latitude * weight for item, weight in zip(observations, weights)),
            sum(item.longitude * weight for item, weight in zip(observations, weights)),
            sum(item.altitude_m * weight for item, weight in zip(observations, weights)),
            min(1.0, sum(item.confidence for item in observations) / len(observations) + 0.05 * (len(observations) - 1)), anchor.observed_at,
            {"sensor_count": str(len(observations))})
