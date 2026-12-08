from pathlib import Path

import yaml

from ...theory.notes import Note


class Tuning:
    def __init__(
        self,
        name: str,
        notes: tuple[Note, ...],
        aliases: tuple[str, ...] = (),
    ):
        self.name = name
        self.notes = notes
        self.aliases = aliases

    @property
    def string_count(self) -> int:
        return len(self.notes)

    @property
    def midi_numbers(self) -> tuple[int, ...]:
        return tuple(note.midi_number for note in self.notes)

    @property
    def pitch_classes(self) -> tuple[int, ...]:
        return tuple(note.pitch_class for note in self.notes)

    def note_at(self, string_number: int) -> Note:
        if not 1 <= string_number <= self.string_count:
            raise ValueError(f"Invalid string number: {string_number}")
        return self.notes[-string_number]


class TuningRegistry:
    def __init__(self, path: Path):
        self._tunings: dict[str, Tuning] = {}
        self._aliases: dict[str, str] = {}

        self._load(path)

    def _load(self, path: Path) -> None:
        with path.open(encoding="utf-8") as file:
            data = yaml.safe_load(file)

        for key, entry in data.items():
            tuning = Tuning(
                name=entry["name"],
                notes=tuple(Note.from_string(value) for value in entry["notes"]),
                aliases=tuple(entry.get("aliases", [])),
            )

            self._tunings[key] = tuning

            for alias in (key, tuning.name, *tuning.aliases):
                self._aliases[self._normalize(alias)] = key

    @staticmethod
    def _normalize(name: str) -> str:
        return name.strip().lower().replace(" ", "_")

    def get(self, name: str) -> Tuning:
        key = self._aliases[self._normalize(name)]
        return self._tunings[key]

    def by_string_count(self, string_count: int) -> tuple[Tuning, ...]:
        return tuple(
            tuning
            for tuning in self._tunings.values()
            if tuning.string_count == string_count
        )

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._tunings)

    @property
    def tunings(self) -> tuple[Tuning, ...]:
        return tuple(self._tunings.values())
