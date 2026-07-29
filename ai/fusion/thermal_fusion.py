"""Thermal camera observation validation adapter."""
from guardian_platform.ai.models.detection import SensorObservation

def normalize(observation: SensorObservation) -> SensorObservation:
    """Accept only thermal-labelled data; thermal decoding belongs in an adapter."""
    if observation.sensor_type.lower() != "thermal":
        raise ValueError("Expected thermal observation")
    return observation
