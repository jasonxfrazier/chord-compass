from collections.abc import Iterable

from ...theory.chords import Chord
from ...theory.scales import Scale
from .fretboard import Fretboard, FretPosition


class FretboardRegion:
    def __init__(
        self,
        fretboard: Fretboard,
        start_fret: int,
        end_fret: int,
    ):
        if not 0 <= start_fret <= end_fret <= fretboard.instrument.fret_count:
            raise ValueError("Invalid fretboard region")

        self.fretboard = fretboard
        self.start_fret = start_fret
        self.end_fret = end_fret

    @property
    def frets(self) -> range:
        return range(self.start_fret, self.end_fret + 1)

    @property
    def fret_count(self) -> int:
        return len(self.frets)

    @property
    def positions(self) -> tuple[FretPosition, ...]:
        return tuple(
            self.fretboard.position_at(string.number, fret)
            for string in self.fretboard.instrument.strings
            for fret in self.frets
        )

    @property
    def position_count(self) -> int:
        return self.fret_count * self.fretboard.instrument.string_count

    def find_pitch_classes(
        self,
        pitch_classes: Iterable[int],
    ) -> tuple[FretPosition, ...]:
        targets = set(pitch_classes)

        return tuple(
            position for position in self.positions if position.pitch_class in targets
        )

    def find_scale(self, scale: Scale) -> tuple[FretPosition, ...]:
        return self.find_pitch_classes(scale.pitch_classes)

    def find_chord(self, chord: Chord) -> tuple[FretPosition, ...]:
        return self.find_pitch_classes(chord.pitch_classes)
