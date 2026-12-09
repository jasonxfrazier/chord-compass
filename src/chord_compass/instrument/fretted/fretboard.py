from collections.abc import Iterable
from dataclasses import dataclass

from ...theory.chords import Chord
from ...theory.notes import Note
from ...theory.scales import Scale
from .instruments import Instrument


@dataclass(frozen=True)
class FretPosition:
    string_number: int
    fret: int
    midi_number: int

    @property
    def pitch_class(self) -> int:
        return self.midi_number % 12


class Fretboard:
    def __init__(self, instrument: Instrument):
        self.instrument = instrument

    def position_at(
        self,
        string_number: int,
        fret: int,
    ) -> FretPosition:
        string = self.instrument.string_at(string_number)

        return FretPosition(
            string_number=string_number,
            fret=fret,
            midi_number=string.midi_number_at(fret),
        )

    @property
    def positions(self) -> tuple[FretPosition, ...]:
        return tuple(
            self.position_at(string.number, fret)
            for string in self.instrument.strings
            for fret in string.frets
        )

    @property
    def position_count(self) -> int:
        return sum(len(string.frets) for string in self.instrument.strings)

    def find_midi_number(
        self,
        midi_number: int,
    ) -> tuple[FretPosition, ...]:
        return tuple(
            position
            for position in self.positions
            if position.midi_number == midi_number
        )

    def find_pitch_class(
        self,
        pitch_class: int,
    ) -> tuple[FretPosition, ...]:
        return self.find_pitch_classes((pitch_class,))

    def find_pitch_classes(
        self,
        pitch_classes: Iterable[int],
    ) -> tuple[FretPosition, ...]:
        targets = set(pitch_classes)

        return tuple(
            position for position in self.positions if position.pitch_class in targets
        )

    def find_note(
        self,
        note: Note,
        *,
        match_octave: bool = False,
    ) -> tuple[FretPosition, ...]:
        if match_octave:
            return self.find_midi_number(note.midi_number)

        return self.find_pitch_class(note.pitch_class)

    def find_scale(
        self,
        scale: Scale,
    ) -> tuple[FretPosition, ...]:
        return self.find_pitch_classes(scale.pitch_classes)

    def find_chord(
        self,
        chord: Chord,
    ) -> tuple[FretPosition, ...]:
        return self.find_pitch_classes(chord.pitch_classes)
