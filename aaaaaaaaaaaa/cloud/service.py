"""Fleet registry and integrity-gated remote software update metadata."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Device:
    """Cloud-managed device identity with its approved software version."""
    device_id: str
    version: str
    enabled: bool = True


@dataclass(frozen=True, slots=True)
class UpdatePackage:
    """Update metadata; package signature verification occurs in the deployment adapter."""
    version: str
    sha256: str
    signed: bool


class FleetService:
    """Tracks approved devices and rejects unsigned or malformed updates."""
    def __init__(self) -> None:
        self._devices: dict[str, Device] = {}

    def register(self, device: Device) -> None:
        """Register a unique cloud device identity."""
        if not device.device_id or device.device_id in self._devices:
            raise ValueError("Device ID must be unique and non-empty")
        self._devices[device.device_id] = device

    def validate_update(self, device_id: str, update: UpdatePackage) -> None:
        """Validate update metadata before an external secure delivery workflow runs."""
        if device_id not in self._devices or not self._devices[device_id].enabled:
            raise PermissionError("Device is not authorized")
        if not update.signed or len(update.sha256) != 64:
            raise ValueError("Updates must be signed and SHA-256 identified")
