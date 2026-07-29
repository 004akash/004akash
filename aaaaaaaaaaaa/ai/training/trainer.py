"""Training-job metadata validation; model execution occurs in isolated pipelines."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from guardian_platform.ai.training.dataset_manager import Dataset


class TrainingState(str, Enum):
    """Reviewable training-job lifecycle."""
    QUEUED = "queued"
    VALIDATED = "validated"
    REJECTED = "rejected"


@dataclass(frozen=True, slots=True)
class TrainingJob:
    """Metadata-only job submission for an external isolated training environment."""
    job_id: str
    dataset: Dataset
    requested_model_version: str
    state: TrainingState


class Trainer:
    """Validates that only reviewed, annotated data can enter the training queue."""
    def submit(self, job_id: str, dataset: Dataset, requested_model_version: str) -> TrainingJob:
        """Return validation state; this service intentionally performs no local training."""
        state = TrainingState.VALIDATED if dataset.annotation_status == "approved" and requested_model_version else TrainingState.REJECTED
        return TrainingJob(job_id, dataset, requested_model_version, state)
