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
