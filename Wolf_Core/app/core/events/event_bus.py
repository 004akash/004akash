"""
Wolf Platform
Wolf Core

Module: Event Bus

Description:
Central event dispatcher for Wolf Platform.
"""

from collections import defaultdict

from app.core.events.event import Event
from app.core.events.event_handler import EventHandler


class EventBus:
    """
    Publishes events to registered handlers.
    """

    def __init__(self):

        self._handlers = defaultdict(list)

    def subscribe(
        self,
        event_name: str,
        handler: EventHandler,
    ) -> None:
        """
        Register a handler for an event.
        """

        self._handlers[event_name].append(handler)

    def publish(self, event: Event) -> None:
        """
        Publish an event to all subscribers.
        """

        for handler in self._handlers[event.name]:

            handler.handle(event)