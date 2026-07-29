"""Thread-safe bounded inference performance metrics."""

from __future__ import annotations

from dataclasses import dataclass
from threading import RLock
from time import monotonic


@dataclass(frozen=True, slots=True)
class PerformanceSnapshot:
    """Aggregate model quality and runtime measures for monitoring dashboards."""
    request_count: int
    error_count: int
    mean_latency_ms: float
    accuracy: float | None
    precision: float | None
    recall: float | None
    f1: float | None
    gpu_utilization_percent: float | None


class AIPerformanceMonitor:
    """Records bounded performance summaries without storing raw inference data."""
    def __init__(self) -> None:
        self._count = self._errors = 0
        self._latency_total = 0.0
        self._quality: dict[str, float] = {}
        self._gpu_utilization: float | None = None
        self._lock = RLock()

    def record_inference(self, started_at: float, succeeded: bool) -> None:
        """Record completed inference latency from a monotonic start timestamp."""
        latency_ms = max(0.0, (monotonic() - started_at) * 1_000)
        with self._lock:
            self._count += 1
            self._errors += int(not succeeded)
            self._latency_total += latency_ms

    def set_quality_metrics(self, accuracy: float, precision: float, recall: float, f1: float) -> None:
        """Set validation metrics only when all are normalized probabilities."""
        if any(not 0 <= metric <= 1 for metric in (accuracy, precision, recall, f1)):
            raise ValueError("Quality metrics must be between 0 and 1")
        with self._lock:
            self._quality = {"accuracy": accuracy, "precision": precision, "recall": recall, "f1": f1}

    def set_gpu_utilization(self, utilization_percent: float | None) -> None:
        """Record a trusted external GPU metric, or None when no GPU is configured."""
        if utilization_percent is not None and not 0 <= utilization_percent <= 100:
            raise ValueError("GPU utilization must be a percentage")
        with self._lock:
            self._gpu_utilization = utilization_percent

    def snapshot(self) -> PerformanceSnapshot:
        """Return an immutable aggregate monitoring snapshot."""
        with self._lock:
            return PerformanceSnapshot(self._count, self._errors, self._latency_total / self._count if self._count else 0.0,
                self._quality.get("accuracy"), self._quality.get("precision"), self._quality.get("recall"), self._quality.get("f1"), self._gpu_utilization)
