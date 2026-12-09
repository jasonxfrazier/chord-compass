from dataclasses import dataclass
from pathlib import Path

import yaml

from ..instrument.fretted.fretboard import Fretboard, FretPosition
from ..instrument.fretted.voicings import Voicing


@dataclass(frozen=True)
class ShapePosition:
    string_number: int
    fret_offset: int


class Shape:
    def __init__(
        self,
        name: str,
        positions: tuple[ShapePosition, ...],
        root_position: ShapePosition | None = None,
    ):
        self.name = name
        self.positions = tuple(
            sorted(
                set(positions),
                key=lambda position: (
                    -position.string_number,
                    position.fret_offset,
                ),
            )
        )

        if root_position is not None and root_position not in self.positions:
            raise ValueError("Root position must exist within the shape")

        self.root_position = root_position

    @property
    def position_count(self) -> int:
        return len(self.positions)

    @property
    def string_numbers(self) -> tuple[int, ...]:
        return tuple(
            sorted(
                {position.string_number for position in self.positions},
                reverse=True,
            )
        )

    @property
    def string_count(self) -> int:
        return len(self.string_numbers)

    @property
    def fret_span(self) -> int:
        if not self.positions:
            return 0

        offsets = tuple(position.fret_offset for position in self.positions)

        return max(offsets) - min(offsets)

    def place(
        self,
        fretboard: Fretboard,
        anchor_fret: int,
    ) -> tuple[FretPosition, ...]:
        return tuple(
            fretboard.position_at(
                position.string_number,
                anchor_fret + position.fret_offset,
            )
            for position in self.positions
        )

    def to_voicing(
        self,
        fretboard: Fretboard,
        anchor_fret: int,
    ) -> Voicing:
        return Voicing(self.place(fretboard, anchor_fret))


class ShapeRegistry:
    def __init__(self, path: Path):
        self._shapes: dict[str, Shape] = {}
        self._aliases: dict[str, str] = {}
        self._load(path)

    def _load(self, path: Path) -> None:
        with path.open(encoding="utf-8") as file:
            data = yaml.safe_load(file)

        for key, entry in data.items():
            root = entry.get("root_position")

            shape = Shape(
                name=entry["name"],
                positions=tuple(
                    ShapePosition(
                        string_number=position["string_number"],
                        fret_offset=position["fret_offset"],
                    )
                    for position in entry["positions"]
                ),
                root_position=(
                    ShapePosition(
                        string_number=root["string_number"],
                        fret_offset=root["fret_offset"],
                    )
                    if root is not None
                    else None
                ),
            )

            self._shapes[key] = shape

            for alias in (key, shape.name, *entry.get("aliases", [])):
                self._aliases[self._normalize(alias)] = key

    @staticmethod
    def _normalize(name: str) -> str:
        return name.strip().lower().replace(" ", "_")

    def get(self, name: str) -> Shape:
        key = self._aliases[self._normalize(name)]
        return self._shapes[key]

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._shapes)

    @property
    def shapes(self) -> tuple[Shape, ...]:
        return tuple(self._shapes.values())
