"""Track-association protocol."""

from __future__ import annotations

from typing import Protocol

from guardian_platform.ai.models.detection import Detection
from guardian_platform.ai.models.track import Track


class Tracker(Protocol):
    """Contract for multi-target track managers."""
    def update(self, detection: Detection) -> Track: """Associate and update a single object track."""
