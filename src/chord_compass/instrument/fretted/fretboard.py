from dataclasses import dataclass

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
