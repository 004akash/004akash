"""Thread-safe enforcement of the Guardian service lifecycle state machine."""

from __future__ import annotations

from collections.abc import Callable
from threading import RLock

from guardian_platform.launcher.exceptions import InvalidTransitionError
from guardian_platform.launcher.models import ServiceState, ServiceStatus

_ALLOWED_TRANSITIONS: dict[ServiceState, frozenset[ServiceState]] = {
    ServiceState.REGISTERED: frozenset({ServiceState.STARTING, ServiceState.STOPPED}),
    ServiceState.STARTING: frozenset({ServiceState.RUNNING, ServiceState.FAILED}),
    ServiceState.RUNNING: frozenset({ServiceState.STOPPING, ServiceState.FAILED}),
    ServiceState.STOPPING: frozenset({ServiceState.STOPPED, ServiceState.FAILED}),
    ServiceState.STOPPED: frozenset({ServiceState.STARTING}),
    ServiceState.FAILED: frozenset({ServiceState.STOPPING, ServiceState.STOPPED, ServiceState.STARTING}),
}

LifecycleListener = Callable[[ServiceStatus], None]


class Lifecycle:
    """Owns service states and rejects invalid lifecycle transitions.

    State records are copied for callers. Listeners are invoked outside the
    internal lock, so monitoring callbacks cannot block lifecycle changes.
    """
    def __init__(self) -> None:
        self._statuses: dict[str, ServiceStatus] = {}
        self._listeners: list[LifecycleListener] = []
        self._lock = RLock()

    def register(self, name: str) -> ServiceStatus:
        """Create the initial registered state for a unique service name."""
        with self._lock:
            if name in self._statuses:
                raise InvalidTransitionError(f"Service already has a lifecycle: {name}")
            status = ServiceStatus(name, ServiceState.REGISTERED)
            self._statuses[name] = status
        self._notify(status)
        return status

    def transition(self, name: str, target: ServiceState, error: str | None = None) -> ServiceStatus:
        """Apply a permitted transition and return a new immutable status snapshot."""
        with self._lock:
            current = self._statuses.get(name)
            if current is None:
                raise InvalidTransitionError(f"Service has no lifecycle: {name}")
            if target not in _ALLOWED_TRANSITIONS[current.state]:
                raise InvalidTransitionError(f"Cannot transition {name} from {current.state.value} to {target.value}")
            status = ServiceStatus(name, target, error=error)
            self._statuses[name] = status
        self._notify(status)
        return status

    def status(self, name: str) -> ServiceStatus:
        """Read the current status for a registered lifecycle."""
        with self._lock:
            try:
                return self._statuses[name]
            except KeyError as exc:
                raise InvalidTransitionError(f"Service has no lifecycle: {name}") from exc

    def all_statuses(self) -> tuple[ServiceStatus, ...]:
        """Return lifecycle statuses ordered by service name for stable observability."""
        with self._lock:
            return tuple(self._statuses[name] for name in sorted(self._statuses))

    def subscribe(self, listener: LifecycleListener) -> None:
        """Register an observability listener; it receives future transitions only."""
        if not callable(listener):
            raise ValueError("Lifecycle listener must be callable")
        with self._lock:
            self._listeners.append(listener)

    def _notify(self, status: ServiceStatus) -> None:
        with self._lock:
            listeners = tuple(self._listeners)
        for listener in listeners:
            try:
                listener(status)
            except Exception:
                # Observability must never change whether a platform service starts.
                continue
