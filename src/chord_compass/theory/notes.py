from typing import ClassVar

NATURAL_PITCH_CLASSES = {
    "C": 0,
    "D": 2,
    "E": 4,
    "F": 5,
    "G": 7,
    "A": 9,
    "B": 11,
}
REFERENCE_FREQUENCY = 440.0
REFERENCE_MIDI_NUMBER = 69


class Note:
    __accidental_ascii: ClassVar[dict[int, str]] = {
        0: "",
        1: "#",
        -1: "b",
    }

    def __init__(self, letter: str, accidental: int, octave: int):
        self.letter = letter.upper() if letter.upper() in NATURAL_PITCH_CLASSES else "C"
        self.accidental = 0 if accidental not in range(-1, 2) else accidental
        self.octave = 4 if octave not in range(-1, 10) else octave

    @property
    def pitch_class(self) -> int:
        return (NATURAL_PITCH_CLASSES[self.letter] + self.accidental) % 12

    @property
    def midi_number(self) -> int:
        return (
            12 * (self.octave + 1)
            + NATURAL_PITCH_CLASSES[self.letter]
            + self.accidental
        )

    @property
    def frequency(self) -> float:
        return REFERENCE_FREQUENCY * 2 ** (
            (self.midi_number - REFERENCE_MIDI_NUMBER) / 12
        )

    @property
    def name(self) -> str:
        return f"{self.letter}{self.__accidental_ascii.get(self.accidental)}"

    @property
    def full_name(self) -> str:
        return f"{self.name}{self.octave}"
