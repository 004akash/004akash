"""Validated sensor registration and telemetry ingestion through Guardian Core."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from enum import Enum

from guardian_platform.core.models import TelemetryRecord
from guardian_platform.core.telemetry import TelemetryManager

logger = logging.getLogger(__name__)


class SensorType(str, Enum):
    """Supported high-level sensor categories."""
    RADAR = "radar"
    RF = "rf"
    ELECTRO_OPTICAL = "electro_optical"
    THERMAL = "thermal"


@dataclass(frozen=True, slots=True)
class Sensor:
    """Registered identity of an authenticated sensor integration."""
    sensor_id: str
    sensor_type: SensorType
    enabled: bool = True


class SensorService:
    """Accepts data only from registered enabled sensor identifiers."""
    def __init__(self, telemetry: TelemetryManager) -> None:
        self._telemetry, self._sensors = telemetry, {}

    def register(self, sensor: Sensor) -> None:
        """Register a unique sensor before it can send measurements."""
        if not sensor.sensor_id or sensor.sensor_id in self._sensors:
            raise ValueError("Sensor ID must be unique and non-empty")
        self._sensors[sensor.sensor_id] = sensor

    def ingest(self, sensor_id: str, values: dict[str, object]) -> None:
        """Validate source and forward sensor telemetry to the Core boundary."""
        sensor = self._sensors.get(sensor_id)
        if sensor is None or not sensor.enabled:
            logger.warning("Rejected sensor data: source=%s", sensor_id)
            raise PermissionError("Sensor is not authorized to publish")
        if not values:
            raise ValueError("Sensor values cannot be empty")
        self._telemetry.receive(TelemetryRecord(sensor_id, values))
