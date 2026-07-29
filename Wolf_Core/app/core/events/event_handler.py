"""
Wolf Platform
Wolf Core

Module: Event Handler

Description:
Base class for all event handlers.
"""

from abc import ABC, abstractmethod

from app.core.events.event import Event


class EventHandler(ABC):
    """
    Base class for event handlers.
    """

    @abstractmethod
    def handle(self, event: Event) -> None:
        """
        Handle an incoming event.
        """
        pass