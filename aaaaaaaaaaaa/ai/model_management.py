"""Approved model metadata registry with integrity and rollback controls."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from guardian_platform.security.integrity import IntegrityService


class ModelStatus(str, Enum):
    """Strict model lifecycle states; only approved models may be activated."""
    CANDIDATE = "candidate"
    APPROVED = "approved"
    RETIRED = "retired"


@dataclass(frozen=True, slots=True)
class ModelArtifact:
    """Signed-off model metadata; artifact bytes are not deserialized by this registry."""
    name: str
    version: str
    path: Path
    sha256: str
    status: ModelStatus
    metrics: dict[str, float]

    def __post_init__(self) -> None:
        if not self.name or not self.version or len(self.sha256) != 64:
            raise ValueError("Model identity or checksum is invalid")
        if any(not 0 <= value <= 1 for value in self.metrics.values()):
            raise ValueError("Model quality metrics must be probabilities")


class ModelManager:
    """Activates only integrity-verified, deployment-approved model metadata.

    It deliberately does not use pickle or execute model artifacts. A framework
    adapter must use a format approved by the deployment security review.
    """
    def __init__(self, minimum_f1: float = 0.70) -> None:
        self._minimum_f1, self._models, self._active = minimum_f1, {}, {}

    def register(self, artifact: ModelArtifact) -> None:
        """Register an immutable model version after local checksum verification."""
        if artifact.status is not ModelStatus.APPROVED or artifact.metrics.get("f1", 0.0) < self._minimum_f1:
            raise ValueError("Only approved models meeting quality gates may be registered")
        IntegrityService.verify(artifact.path, artifact.sha256)
        key = (artifact.name, artifact.version)
        if key in self._models:
            raise ValueError("Model version already exists")
        self._models[key] = artifact

    def activate(self, name: str, version: str) -> ModelArtifact:
        """Activate a registered model version; requires a separate authorization boundary."""
        artifact = self._models.get((name, version))
        if artifact is None:
            raise KeyError("Model version is not registered")
        self._active[name] = artifact
        return artifact

    def rollback(self, name: str, approved_version: str) -> ModelArtifact:
        """Explicitly return a named model to an earlier reviewed version."""
        return self.activate(name, approved_version)

    def active(self, name: str) -> ModelArtifact:
        """Return currently active metadata or raise if none was approved."""
        return self._active[name]
