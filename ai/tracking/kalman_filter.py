"""Minimal alpha-beta smoothing filter used without external numerical dependencies."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SmoothedValue:
    """Filtered scalar position and velocity estimate."""
    position: float
    velocity: float


class AlphaBetaFilter:
    """Stable scalar smoothing approximation for bounded sampling intervals."""
    def __init__(self, alpha: float = 0.85, beta: float = 0.005) -> None:
        if not 0 < alpha <= 1 or not 0 <= beta <= 1:
            raise ValueError("Filter gains are invalid")
        self._alpha, self._beta, self._state = alpha, beta, None

    def update(self, measurement: float, dt_seconds: float) -> SmoothedValue:
        """Update state from one finite measurement and positive time delta."""
        if not isinstance(measurement, (float, int)) or not 0 < dt_seconds <= 60:
            raise ValueError("Measurement or sampling interval is invalid")
        if self._state is None:
            self._state = SmoothedValue(float(measurement), 0.0)
            return self._state
        predicted = self._state.position + self._state.velocity * dt_seconds
        residual = float(measurement) - predicted
        self._state = SmoothedValue(predicted + self._alpha * residual,
                                    self._state.velocity + self._beta * residual / dt_seconds)
        return self._state
