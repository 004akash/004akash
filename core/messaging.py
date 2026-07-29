"""Reliable in-memory message broker reference implementation.

Production deployments should replace this adapter with an authenticated broker
such as NATS, RabbitMQ, or a managed queue.  The explicit acknowledgement and
dead-letter behavior is retained as the integration contract.
"""

from __future__ import annotations

import logging
from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass, field
from uuid import uuid4

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class Message:
    """An immutable routed command or notification."""
    topic: str
    payload: dict[str, object]
    message_id: str = field(default_factory=lambda: str(uuid4()))
    attempts: int = 0


MessageConsumer = Callable[[Message], None]


class MessageBus:
    """Routes messages with bounded retry and dead-letter protection."""

    def __init__(self, max_attempts: int = 3) -> None:
        if max_attempts < 1:
            raise ValueError("max_attempts must be positive")
        self._max_attempts = max_attempts
        self._consumers: dict[str, list[MessageConsumer]] = defaultdict(list)
        self._dead_letters: deque[Message] = deque()

    def subscribe(self, topic: str, consumer: MessageConsumer) -> None:
        """Attach a consumer to a known message topic."""
        if not topic or not callable(consumer):
            raise ValueError("Topic and callable consumer are required")
        self._consumers[topic].append(consumer)

    def publish(self, message: Message) -> None:
        """Deliver a message, retaining irrecoverable messages for investigation."""
        consumers = self._consumers[message.topic]
        if not consumers:
            self._dead_letters.append(message)
            logger.warning("Message has no consumer: topic=%s id=%s", message.topic, message.message_id)
            return
        for consumer in consumers:
            try:
                consumer(message)
            except Exception:
                logger.exception("Consumer failure: topic=%s id=%s", message.topic, message.message_id)
                retry = Message(message.topic, message.payload, message.message_id, message.attempts + 1)
                if retry.attempts >= self._max_attempts:
                    self._dead_letters.append(retry)
                else:
                    self.publish(retry)

    def dead_letters(self) -> tuple[Message, ...]:
        """Return a read-only snapshot of failed messages."""
        return tuple(self._dead_letters)
