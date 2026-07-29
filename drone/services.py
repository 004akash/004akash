"""Safe abstractions for mission and vehicle control integrations."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class MissionState(str, Enum):
    """Lifecycle state of a drone mission."""
    PLANNED = "planned"
    ACTIVE = "active"
    RETURNING_HOME = "returning_home"
    COMPLETE = "complete"


@dataclass(slots=True)
class Mission:
    """A validated, high-level mission descriptor."""
    mission_id: str
    drone_id: str
    state: MissionState = MissionState.PLANNED


class MissionService:
    """Manages mission state only; hardware execution belongs in an adapter."""
    def activate(self, mission: Mission) -> Mission:
        """Move a planned mission to active state."""
        if mission.state is not MissionState.PLANNED:
            raise ValueError("Only planned missions can be activated")
        mission.state = MissionState.ACTIVE
        return mission
