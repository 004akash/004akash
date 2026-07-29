"""Allow-listed plugin registration with API version compatibility checks."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Protocol

logger = logging.getLogger(__name__)


class Plugin(Protocol):
    """Minimum contract for plugins loaded by a deployment-approved registry."""
    name: str
    api_version: str

    def start(self) -> None: """Initialize plugin resources."""
    def stop(self) -> None: """Release plugin resources."""


@dataclass(frozen=True, slots=True)
class PluginMetadata:
    """Verified plugin identity returned to platform services."""
    name: str
    api_version: str


class PluginManager:
    """Registers already-instantiated trusted plugins; never imports arbitrary paths."""

    def __init__(self, api_version: str, allowlist: frozenset[str]) -> None:
        self._api_version, self._allowlist, self._plugins = api_version, allowlist, {}

    def register(self, plugin: Plugin) -> PluginMetadata:
        """Start a compatible plugin only when explicitly allowed by configuration."""
        if plugin.name not in self._allowlist:
            raise PermissionError("Plugin is not deployment-approved")
        if plugin.api_version != self._api_version:
            raise ValueError("Plugin API version is incompatible")
        if plugin.name in self._plugins:
            raise ValueError("Plugin is already registered")
        try:
            plugin.start()
            self._plugins[plugin.name] = plugin
            return PluginMetadata(plugin.name, plugin.api_version)
        except Exception:
            logger.exception("Plugin startup failed: %s", plugin.name)
            raise

    def stop_all(self) -> None:
        """Stop every active plugin, isolating failures at the plugin boundary."""
        for plugin in tuple(self._plugins.values()):
            try:
                plugin.stop()
            except Exception:
                logger.exception("Plugin shutdown failed: %s", plugin.name)
