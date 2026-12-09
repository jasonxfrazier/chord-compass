from pathlib import Path

from ..instruments import InstrumentRegistry
from ..tunings import TuningRegistry


def get_tuning_registry() -> TuningRegistry:
    path = Path(__file__).parent / "data" / "tunings.yaml"
    return TuningRegistry(path)


def get_instrument_registry() -> InstrumentRegistry:
    path = Path(__file__).parent / "data" / "instruments.yaml"
    return InstrumentRegistry(path, get_tuning_registry())
