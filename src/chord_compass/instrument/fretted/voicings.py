from ...theory.chords import Chord
from .fretboard import FretPosition


class Voicing:
    def __init__(self, positions: tuple[FretPosition, ...]):
        string_numbers = tuple(position.string_number for position in positions)

        if len(set(string_numbers)) != len(string_numbers):
            raise ValueError("Multiple positions on the same string")

        self.positions = tuple(
            sorted(
                positions,
                key=lambda position: position.string_number,
                reverse=True,
            )
        )

    @property
    def note_count(self) -> int:
        return len(self.positions)

    @property
    def midi_numbers(self) -> tuple[int, ...]:
        return tuple(position.midi_number for position in self.positions)

    @property
    def pitch_classes(self) -> tuple[int, ...]:
        return tuple(position.pitch_class for position in self.positions)

    @property
    def unique_pitch_classes(self) -> frozenset[int]:
        return frozenset(self.pitch_classes)

    @property
    def bass(self) -> FretPosition | None:
        return min(
            self.positions,
            key=lambda position: position.midi_number,
            default=None,
        )

    @property
    def soprano(self) -> FretPosition | None:
        return max(
            self.positions,
            key=lambda position: position.midi_number,
            default=None,
        )


class ChordVoicing:
    def __init__(self, chord: Chord, voicing: Voicing):
        self.chord = chord
        self.voicing = voicing

    @property
    def expected_pitch_classes(self) -> frozenset[int]:
        return frozenset(self.chord.pitch_classes)

    @property
    def present_pitch_classes(self) -> frozenset[int]:
        return self.voicing.unique_pitch_classes

    @property
    def missing_pitch_classes(self) -> frozenset[int]:
        return self.expected_pitch_classes - self.present_pitch_classes

    @property
    def extra_pitch_classes(self) -> frozenset[int]:
        return self.present_pitch_classes - self.expected_pitch_classes

    @property
    def has_root(self) -> bool:
        return self.chord.root.pitch_class in self.present_pitch_classes

    @property
    def is_complete(self) -> bool:
        return not self.missing_pitch_classes

    @property
    def is_exact(self) -> bool:
        return self.is_complete and not self.extra_pitch_classes

    @property
    def inversion(self) -> int | None:
        bass = self.voicing.bass

        if bass is None:
            return None

        pitch_classes = self.chord.pitch_classes

        if bass.pitch_class not in pitch_classes:
            return None

        return pitch_classes.index(bass.pitch_class)
