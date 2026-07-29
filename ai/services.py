"""Compatibility imports for Guardian AI's separate subsystem modules.

New code should import the specialised packages under `guardian_platform.ai`.
"""

from __future__ import annotations

from guardian_platform.ai.decision.decision_engine import DecisionSupportEngine
from guardian_platform.ai.detection.detector import Detector
from guardian_platform.ai.models.detection import Detection

DecisionEngine = DecisionSupportEngine

__all__ = ["DecisionEngine", "Detection", "Detector"]
