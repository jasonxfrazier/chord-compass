from pathlib import Path

from ..tunings import TuningRegistry


def get_tuning_registry() -> TuningRegistry:
    path = Path(__file__).parent / "data" / "tunings.yaml"
    return TuningRegistry(path)
