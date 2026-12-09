from pathlib import Path

from ....shapes.shapes import ShapeRegistry
from ..instruments import InstrumentRegistry
from ..tunings import TuningRegistry


def get_tuning_registry() -> TuningRegistry:
    path = Path(__file__).parent / "data" / "tunings.yaml"
    return TuningRegistry(path)


def get_instrument_registry() -> InstrumentRegistry:
    path = Path(__file__).parent / "data" / "instruments.yaml"
    return InstrumentRegistry(path, get_tuning_registry())


def get_caged_registry() -> ShapeRegistry:
    path = Path(__file__).parent / "data" / "caged.yaml"
    return ShapeRegistry(path)
