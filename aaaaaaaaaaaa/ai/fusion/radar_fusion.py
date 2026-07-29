"""Radar observation validation adapter."""
from guardian_platform.ai.models.detection import SensorObservation

def normalize(observation: SensorObservation) -> SensorObservation:
    """Accept only radar-labelled data; hardware decoding belongs in an adapter."""
    if observation.sensor_type.lower() != "radar":
        raise ValueError("Expected radar observation")
    return observation
