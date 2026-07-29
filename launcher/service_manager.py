"""Dependency-aware, fail-closed service startup and shutdown orchestration."""

from __future__ import annotations

import logging
from collections.abc import Iterable
from typing import Protocol

from guardian_platform.launcher.exceptions import ServiceStartError, ServiceStopError
from guardian_platform.launcher.lifecycle import Lifecycle
from guardian_platform.launcher.models import ServiceDefinition, ServiceState, ServiceStatus
from guardian_platform.launcher.registry import ServiceRegistry

logger = logging.getLogger(__name__)


class ManagedService(Protocol):
    """Minimal synchronous service interface controlled by the launcher."""
    definition: ServiceDefinition

    def start(self) -> None: """Allocate resources and become ready to serve."""
    def stop(self) -> None: """Release resources; implementations should be idempotent."""


class ServiceManager:
    """Starts dependencies first and shuts down dependants first.

    Failed critical startup causes previously started services in this request to
    be stopped in reverse dependency order. Error messages are intentionally
    summarized to prevent accidental secret or traceback disclosure.
    """
    def __init__(self, registry: ServiceRegistry | None = None, lifecycle: Lifecycle | None = None) -> None:
        self.registry = registry or ServiceRegistry()
        self.lifecycle = lifecycle or Lifecycle()
        self._services: dict[str, ManagedService] = {}

    def register(self, service: ManagedService) -> None:
        """Register a concrete service and create its initial lifecycle state."""
        self.registry.register(service.definition)
        self._services[service.definition.name] = service
        self.lifecycle.register(service.definition.name)

    def start_all(self, selected: Iterable[str] | None = None) -> tuple[ServiceStatus, ...]:
        """Start selected services plus prerequisites in validated dependency order."""
        started_now: list[str] = []
        try:
            for name in self.registry.startup_order(selected):
                if self.lifecycle.status(name).state is ServiceState.RUNNING:
                    continue
                self._start_one(name)
                started_now.append(name)
        except ServiceStartError:
            self._rollback(started_now)
            raise
        return self.statuses()

    def stop_all(self, selected: Iterable[str] | None = None) -> tuple[ServiceStatus, ...]:
        """Stop selected services in reverse dependency order without cascading errors."""
        errors: list[str] = []
        for name in reversed(self.registry.startup_order(selected)):
            state = self.lifecycle.status(name).state
            if state in {ServiceState.RUNNING, ServiceState.FAILED}:
                try:
                    self._stop_one(name)
                except ServiceStopError as exc:
                    errors.append(str(exc))
        if errors:
            raise ServiceStopError("; ".join(errors))
        return self.statuses()

    def statuses(self) -> tuple[ServiceStatus, ...]:
        """Return stable, immutable status snapshots for health/monitoring adapters."""
        return self.lifecycle.all_statuses()

    def _start_one(self, name: str) -> None:
        self.lifecycle.transition(name, ServiceState.STARTING)
        try:
            self._services[name].start()
        except Exception as exc:
            summary = self._error_summary(exc)
            self.lifecycle.transition(name, ServiceState.FAILED, summary)
            logger.error("Service startup failed: service=%s error_type=%s", name, type(exc).__name__)
            raise ServiceStartError(f"Service failed to start: {name}") from exc
        self.lifecycle.transition(name, ServiceState.RUNNING)
        logger.info("Service started: service=%s", name)

    def _stop_one(self, name: str) -> None:
        self.lifecycle.transition(name, ServiceState.STOPPING)
        try:
            self._services[name].stop()
        except Exception as exc:
            summary = self._error_summary(exc)
            self.lifecycle.transition(name, ServiceState.FAILED, summary)
            logger.error("Service shutdown failed: service=%s error_type=%s", name, type(exc).__name__)
            raise ServiceStopError(f"Service failed to stop: {name}") from exc
        self.lifecycle.transition(name, ServiceState.STOPPED)
        logger.info("Service stopped: service=%s", name)

    def _rollback(self, names: list[str]) -> None:
        """Best-effort rollback of services started by the current startup request."""
        for name in reversed(names):
            if self.lifecycle.status(name).state is ServiceState.RUNNING:
                try:
                    self._stop_one(name)
                except ServiceStopError:
                    logger.critical("Rollback could not stop service: service=%s", name)

    @staticmethod
    def _error_summary(error: Exception) -> str:
        """Produce a bounded exception type summary without copying sensitive messages."""
        return f"{type(error).__name__}: operation failed"[:500]
