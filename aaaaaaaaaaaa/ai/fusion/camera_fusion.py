"""Electro-optical camera observation validation adapter."""
from guardian_platform.ai.models.detection import SensorObservation

def normalize(observation: SensorObservation) -> SensorObservation:
    """Accept only EO-labelled data; image processing belongs in a model adapter."""
    if observation.sensor_type.lower() not in {"eo", "camera", "electro_optical"}:
        raise ValueError("Expected electro-optical observation")
    return observation
