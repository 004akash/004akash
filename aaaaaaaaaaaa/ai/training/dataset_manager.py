"""Dataset metadata registry; raw data belongs in protected object storage."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Dataset:
    """Immutable metadata for a reviewed training dataset version."""
    dataset_id: str
    version: str
    checksum: str
    annotation_status: str

    def __post_init__(self) -> None:
        if not self.dataset_id or not self.version or len(self.checksum) != 64:
            raise ValueError("Dataset identity or SHA-256 checksum is invalid")


class DatasetManager:
    """Registers immutable dataset metadata and prevents version replacement."""
    def __init__(self) -> None:
        self._datasets: dict[tuple[str, str], Dataset] = {}

    def register(self, dataset: Dataset) -> None:
        """Register a reviewable data-set version once."""
        key = (dataset.dataset_id, dataset.version)
        if key in self._datasets:
            raise ValueError("Dataset version is immutable and already registered")
        self._datasets[key] = dataset
