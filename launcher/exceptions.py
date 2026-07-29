"""Explicit launcher errors that callers can handle without inspecting messages."""


class LauncherError(RuntimeError):
    """Base error for service lifecycle and registry failures."""


class DuplicateServiceError(LauncherError):
    """Raised when a service name is registered more than once."""


class UnknownServiceError(LauncherError):
    """Raised when a requested service or declared dependency is absent."""


class DependencyCycleError(LauncherError):
    """Raised when the registered dependency graph contains a cycle."""


class InvalidTransitionError(LauncherError):
    """Raised when a state change violates the lifecycle state machine."""


class ServiceStartError(LauncherError):
    """Raised when a service cannot complete startup."""


class ServiceStopError(LauncherError):
    """Raised when a service cannot complete shutdown."""
