"""Thread-safe in-process event publishing and subscription."""

from __future__ import annotations

import logging
from collections import defaultdict
from collections.abc import Callable
from threading import RLock

from guardian_platform.core.models import Event

logger = logging.getLogger(__name__)
EventHandler = Callable[[Event], None]


class EventBus:
    """Routes events to exact-topic and wildcard subscribers.

    A production adapter may implement the same interface using NATS, RabbitMQ, or Kafka.
    """

    def __init__(self) -> None:
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)
        self._lock = RLock()

    def subscribe(self, topic: str, handler: EventHandler) -> None:
        """Register a handler for a topic, or `*` for all events."""
        with self._lock:
            self._handlers[topic].append(handler)

    def publish(self, event: Event) -> None:
        """Publish an event without allowing a bad subscriber to halt routing."""
        with self._lock:
            handlers = [*self._handlers[event.topic], *self._handlers["*"]]
        for handler in handlers:
            try:
                handler(event)
            except Exception:  # event boundaries must isolate plugin failures
                logger.exception("Event handler failed for topic=%s", event.topic)
