from pathlib import Path

import yaml

from .strings import String
from .tunings import Tuning, TuningRegistry


class Instrument:
    def __init__(
        self,
        name: str,
        string_count: int,
        fret_count: int,
        tuning: Tuning,
    ):
        if tuning.string_count != string_count:
            raise ValueError("Tuning does not match instrument string count")

        self.name = name
        self.string_count = string_count
        self.fret_count = fret_count
        self.tuning = tuning

        self.strings = tuple(
            String(
                number=number,
                open_note=tuning.note_at(number),
                fret_count=fret_count,
            )
            for number in range(string_count, 0, -1)
        )

    def string_at(self, string_number: int) -> String:
        if not 1 <= string_number <= self.string_count:
            raise ValueError(f"Invalid string number: {string_number}")

        return self.strings[-string_number]


class InstrumentRegistry:
    def __init__(
        self,
        path: Path,
        tuning_registry: TuningRegistry,
    ):
        self._tuning_registry = tuning_registry
        self._configurations: dict[str, dict] = {}

        self._load(path)

    def _load(self, path: Path) -> None:
        with path.open(encoding="utf-8") as file:
            self._configurations = yaml.safe_load(file)

    def get(
        self,
        key: str,
        tuning: str | Tuning | None = None,
    ) -> Instrument:
        config = self._configurations[key]

        if tuning is None:
            tuning = config["default_tuning"]

        if isinstance(tuning, str):
            tuning = self._tuning_registry.get(tuning)

        return Instrument(
            name=config["name"],
            string_count=config["string_count"],
            fret_count=config["fret_count"],
            tuning=tuning,
        )

    def by_string_count(self, string_count: int) -> tuple[str, ...]:
        return tuple(
            key
            for key, config in self._configurations.items()
            if config["string_count"] == string_count
        )

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._configurations)
