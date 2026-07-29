"""
Wolf Platform
Wolf Core

Module: Event

Description:
Represents a system event within Wolf Platform.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Event:
    """
    Represents a platform event.
    """

    name: str

    source: str

    data: dict[str, Any] = field(default_factory=dict)

    timestamp: datetime = field(default_factory=datetime.utcnow)