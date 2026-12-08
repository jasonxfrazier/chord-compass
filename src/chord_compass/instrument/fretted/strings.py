from ...theory.notes import Note


class String:
    def __init__(
        self,
        number: int,
        open_note: Note,
        fret_count: int,
    ):
        self.number = number
        self.open_note = open_note
        self.fret_count = fret_count

    @property
    def frets(self) -> range:
        return range(self.fret_count + 1)

    def midi_number_at(self, fret: int) -> int:
        if fret not in self.frets:
            raise ValueError(f"Invalid fret: {fret}")

        return self.open_note.midi_number + fret

    def pitch_class_at(self, fret: int) -> int:
        return self.midi_number_at(fret) % 12
