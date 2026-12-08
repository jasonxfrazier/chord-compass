from pathlib import Path

import yaml

from .intervals import Interval
from .notes import Note
from .transpose import transpose


class ChordFormula:
    def __init__(
        self,
        name: str,
        suffix: str,
        intervals: tuple[Interval, ...],
        aliases: tuple[str, ...] = (),
    ):
        self.name = name
        self.suffix = suffix
        self.intervals = intervals
        self.aliases = aliases

    @property
    def note_count(self) -> int:
        return len(self.intervals)

    @property
    def semitones(self) -> tuple[int, ...]:
        return tuple(interval.semitones for interval in self.intervals)

    @property
    def pitch_classes(self) -> tuple[int, ...]:
        return tuple(semitone % 12 for semitone in self.semitones)


class ChordRegistry:
    def __init__(self, path: Path | None = None):
        if path is None:
            path = Path(__file__).parent / "data" / "chords.yaml"

        self._formulas: dict[str, ChordFormula] = {}
        self._names: dict[str, str] = {}
        self._symbols: dict[str, str] = {}

        self._load(path)

    def _load(self, path: Path) -> None:
        with path.open(encoding="utf-8") as file:
            data = yaml.safe_load(file)

        for key, entry in data.items():
            formula = ChordFormula(
                name=entry["name"],
                suffix=entry["suffix"],
                intervals=tuple(
                    Interval.from_symbol(symbol) for symbol in entry["intervals"]
                ),
                aliases=tuple(entry.get("aliases", [])),
            )

            self._formulas[key] = formula
            self._names[self._normalize(key)] = key
            self._names[self._normalize(formula.name)] = key

            for symbol in (formula.suffix, *formula.aliases):
                self._symbols[symbol] = key

    @staticmethod
    def _normalize(name: str) -> str:
        return name.strip().lower().replace(" ", "_")

    def get(self, name: str) -> ChordFormula:
        name = name.strip()

        if name in self._symbols:
            return self._formulas[self._symbols[name]]

        key = self._names[self._normalize(name)]
        return self._formulas[key]

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._formulas)

    @property
    def formulas(self) -> tuple[ChordFormula, ...]:
        return tuple(self._formulas.values())


class Chord:
    def __init__(self, root: Note, formula: ChordFormula):
        self.root = root
        self.formula = formula

    @property
    def name(self) -> str:
        return f"{self.root.name} {self.formula.name}"

    @property
    def symbol(self) -> str:
        return f"{self.root.name}{self.formula.suffix}"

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
    def note_count(self) -> int:
        return self.formula.note_count
