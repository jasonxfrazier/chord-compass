from .notes import Note

DIATONIC_INDICES = {
    "C": 0,
    "D": 1,
    "E": 2,
    "F": 3,
    "G": 4,
    "A": 5,
    "B": 6,
}

INTERVAL_BASELINES = {
    1: 0,
    2: 2,
    3: 4,
    4: 5,
    5: 7,
    6: 9,
    7: 11,
}

PERFECT_QUALITY_OFFSETS = {
    "diminished": -1,
    "perfect": 0,
    "augmented": 1,
}

MAJOR_QUALITY_OFFSETS = {
    "diminished": -2,
    "minor": -1,
    "major": 0,
    "augmented": 1,
}

INTERVAL_NAMES = {
    1: "Unison",
    2: "Second",
    3: "Third",
    4: "Fourth",
    5: "Fifth",
    6: "Sixth",
    7: "Seventh",
    8: "Octave",
    9: "Ninth",
    10: "Tenth",
    11: "Eleventh",
    12: "Twelfth",
    13: "Thirteenth",
}

QUALITY_SYMBOLS = {
    "perfect": "P",
    "major": "M",
    "minor": "m",
    "augmented": "A",
    "diminished": "d",
}

SYMBOL_QUALITIES = {
    symbol: quality for quality, symbol in QUALITY_SYMBOLS.items()
}

class Interval:
    def __init__(self, number: int, quality: str, direction: int = 1):
        self.number = number
        self.quality = quality
        self.direction = direction

    @classmethod
    def from_notes(cls, note1: Note, note2: Note) -> "Interval":
        d1 = note1.octave * 7 + DIATONIC_INDICES[note1.letter]
        d2 = note2.octave * 7 + DIATONIC_INDICES[note2.letter]

        diatonic_distance = d2 - d1
        number = abs(diatonic_distance) + 1

        chromatic_distance = note2.midi_number - note1.midi_number

        if diatonic_distance != 0:
            direction = 1 if diatonic_distance > 0 else -1
        else:
            direction = 1 if chromatic_distance >= 0 else -1

        baseline = cls._baseline(number)
        offset = (chromatic_distance * direction) - baseline

        offsets = cls._quality_offsets(cls._simple_number(number))

        quality = next(
            (q for q, value in offsets.items() if value == offset),
            None,
        )

        if quality is None:
            raise ValueError("Unsupported interval quality")

        return cls(number, quality, direction)
    
    @classmethod
    def from_symbol(cls, symbol: str, direction: int = 1) -> "Interval":
        return cls(int(symbol[1:]), SYMBOL_QUALITIES[symbol[0]], direction)
    
    @staticmethod
    def _simple_number(number: int) -> int:
        return ((number - 1) % 7) + 1

    @staticmethod
    def _octave_span(number: int) -> int:
        return (number - 1) // 7

    @staticmethod
    def _baseline(number: int) -> int:
        simple = Interval._simple_number(number)
        octaves = Interval._octave_span(number)
        return INTERVAL_BASELINES[simple] + (12 * octaves)

    @staticmethod
    def _quality_offsets(simple_number: int) -> dict[str, int]:
        return (
            PERFECT_QUALITY_OFFSETS
            if simple_number in (1, 4, 5)
            else MAJOR_QUALITY_OFFSETS
        )

    @property
    def diatonic_steps(self) -> int:
        return (self.number - 1) * self.direction

    @property
    def simple_number(self) -> int:
        return self._simple_number(self.number)

    @property
    def octave_span(self) -> int:
        return self._octave_span(self.number)

    @property
    def baseline(self) -> int:
        return self._baseline(self.number)

    @property
    def semitones(self) -> int:
        offsets = self._quality_offsets(self.simple_number)
        return (self.baseline + offsets[self.quality]) * self.direction

    @property
    def name(self) -> str:
        number_name = INTERVAL_NAMES.get(self.number, str(self.number))
        return f"{self.quality.capitalize()} {number_name}"

    @property
    def symbol(self) -> str:
        return f"{QUALITY_SYMBOLS[self.quality]}{self.number}"
