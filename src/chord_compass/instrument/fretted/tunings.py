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
