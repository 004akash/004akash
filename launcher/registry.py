"""Service registry and dependency-graph validation for the launcher."""

from __future__ import annotations

from collections.abc import Iterable

from guardian_platform.launcher.exceptions import DependencyCycleError, DuplicateServiceError, UnknownServiceError
from guardian_platform.launcher.models import ServiceDefinition


class ServiceRegistry:
    """Stores service definitions and calculates deterministic startup order."""
    def __init__(self) -> None:
        self._definitions: dict[str, ServiceDefinition] = {}

    def register(self, definition: ServiceDefinition) -> None:
        """Add a definition; actual dependency resolution happens before launch."""
        if definition.name in self._definitions:
            raise DuplicateServiceError(f"Service already registered: {definition.name}")
        self._definitions[definition.name] = definition

    def get(self, name: str) -> ServiceDefinition:
        """Return one definition or a typed error for an unknown service."""
        try:
            return self._definitions[name]
        except KeyError as exc:
            raise UnknownServiceError(f"Unknown service: {name}") from exc

    def definitions(self) -> tuple[ServiceDefinition, ...]:
        """Return all definitions ordered by safe service name."""
        return tuple(self._definitions[name] for name in sorted(self._definitions))

    def startup_order(self, selected: Iterable[str] | None = None) -> tuple[str, ...]:
        """Topologically sort selected services and all their dependencies.

        The deterministic result starts each dependency before its consumers and
        rejects unknown dependencies and dependency cycles before anything starts.
        """
        requested = set(self._definitions) if selected is None else set(selected)
        for name in requested:
            self.get(name)
        ordered: list[str] = []
        visiting, visited = set(), set()

        def visit(name: str) -> None:
            if name in visited:
                return
            if name in visiting:
                raise DependencyCycleError(f"Dependency cycle includes: {name}")
            visiting.add(name)
            for dependency in sorted(self.get(name).dependencies):
                self.get(dependency)
                visit(dependency)
            visiting.remove(name)
            visited.add(name)
            ordered.append(name)

        for name in sorted(requested):
            visit(name)
        return tuple(ordered)
