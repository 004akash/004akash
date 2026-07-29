"""RF observation validation adapter."""
from guardian_platform.ai.models.detection import SensorObservation

def normalize(observation: SensorObservation) -> SensorObservation:
    """Accept only RF-labelled data; signal decoding belongs in an adapter."""
    if observation.sensor_type.lower() != "rf":
        raise ValueError("Expected RF observation")
    return observation
