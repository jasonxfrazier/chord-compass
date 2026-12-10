from itertools import pairwise
from pathlib import Path

import yaml

from .intervals import Interval
from .notes import Note
from .transpose import transpose


class ScaleFormula:
    def __init__(
        self,
        name: str,
        intervals: tuple[Interval, ...],
        aliases: tuple[str, ...] = (),
    ):
        self.name = name
        self.intervals = intervals
        self.aliases = aliases

    @property
    def degree_count(self) -> int:
        return len(self.intervals)

    @property
    def semitones(self) -> tuple[int, ...]:
        return tuple(interval.semitones for interval in self.intervals)

    @property
    def steps(self) -> tuple[int, ...]:
        semitones = (*self.semitones, 12)
        return tuple(end - start for start, end in pairwise(semitones))


class ScaleRegistry:
    def __init__(self, path: Path | None = None):
        if path is None:
            path = Path(__file__).parent / "data" / "scales.yaml"
        self._formulas: dict[str, ScaleFormula] = {}
        self._aliases: dict[str, str] = {}
        self._load(path)

    def _load(self, path: Path) -> None:
        with path.open(encoding="utf-8") as file:
            data = yaml.safe_load(file)

        for key, entry in data.items():
            formula = ScaleFormula(
                name=entry["name"],
                intervals=tuple(
                    Interval.from_symbol(symbol) for symbol in entry["intervals"]
                ),
                aliases=tuple(entry.get("aliases", [])),
            )
            self._formulas[key] = formula
            for alias in (formula.name, *formula.aliases):
                self._aliases[self._normalize(alias)] = key

    @staticmethod
    def _normalize(name: str) -> str:
        return name.strip().lower().replace(" ", "_")

    def get(self, name: str) -> ScaleFormula:
        key = self._normalize(name)
        key = self._aliases.get(key, key)
        return self._formulas[key]

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._formulas)

    @property
    def formulas(self) -> tuple[ScaleFormula, ...]:
        return tuple(self._formulas.values())


class Scale:
    def __init__(self, root: Note, formula: ScaleFormula):
        self.root = root
        self.formula = formula

    @property
    def name(self) -> str:
        return f"{self.root.name} {self.formula.name}"

    @property
    def notes(self) -> tuple[Note, ...]:
        return tuple(
            transpose(self.root, interval) for interval in self.formula.intervals
        )

    @property
    def pitch_classes(self) -> tuple[int, ...]:
        return tuple(
            (self.root.pitch_class + semitone) % 12
            for semitone in self.formula.semitones
        )

    @property
    def degree_count(self) -> int:
        return self.formula.degree_count
