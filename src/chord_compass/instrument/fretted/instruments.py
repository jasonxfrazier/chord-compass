from .strings import String
from .tunings import Tuning


class Instrument:
    def __init__(
        self,
        name: str,
        string_count: int,
        fret_count: int,
        tuning: Tuning,
    ):
        if tuning.string_count != string_count:
            raise ValueError("Tuning does not match instrument string count")

        self.name = name
        self.string_count = string_count
        self.fret_count = fret_count
        self.tuning = tuning

        self.strings = tuple(
            String(
                number=number,
                open_note=tuning.note_at(number),
                fret_count=fret_count,
            )
            for number in range(string_count, 0, -1)
        )

    def string_at(self, string_number: int) -> String:
        if not 1 <= string_number <= self.string_count:
            raise ValueError(f"Invalid string number: {string_number}")

        return self.strings[-string_number]
