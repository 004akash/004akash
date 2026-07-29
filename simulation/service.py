"""Deterministic scenario catalog and safe telemetry replay abstractions."""

from __future__ import annotations

from dataclasses import dataclass

from guardian_platform.core.models import TelemetryRecord
from guardian_platform.core.telemetry import TelemetryManager


@dataclass(frozen=True, slots=True)
class Scenario:
    """A named, non-production simulation data set."""
    scenario_id: str
    description: str
    records: tuple[TelemetryRecord, ...]


class SimulationService:
    """Replays explicit test scenarios into the same telemetry interfaces as sensors."""
    def __init__(self, telemetry: TelemetryManager) -> None:
        self._telemetry, self._scenarios = telemetry, {}

    def add_scenario(self, scenario: Scenario) -> None:
        """Register a uniquely identified scenario with bounded data ownership."""
        if not scenario.scenario_id or scenario.scenario_id in self._scenarios:
            raise ValueError("Scenario ID must be unique and non-empty")
        self._scenarios[scenario.scenario_id] = scenario

    def replay(self, scenario_id: str) -> int:
        """Replay known records and return the number submitted to Core."""
        scenario = self._scenarios.get(scenario_id)
        if scenario is None:
            raise KeyError("Unknown scenario")
        for record in scenario.records:
            self._telemetry.receive(record)
        return len(scenario.records)
