import pytest

from chord_compass.theory.notes import Note


@pytest.mark.parametrize(
    "letter, accidental, octave, pitch_class, midi, frequency, name",
    [
        ("C", 0, 4, 0, 60, 261.6256, "C"),
        ("A", 0, 4, 9, 69, 440.0, "A"),
        ("A", 0, 5, 9, 81, 880.0, "A"),
        ("A", 0, 3, 9, 57, 220.0, "A"),
        ("C", 1, 4, 1, 61, 277.1826, "C#"),
        ("D", -1, 4, 1, 61, 277.1826, "Db"),
        ("B", 1, 4, 0, 72, 523.2511, "B#"),
        ("C", -1, 4, 11, 59, 246.9417, "Cb"),
        ("C", 0, -1, 0, 0, 8.1758, "C"),
        ("G", 0, 9, 7, 127, 12543.8540, "G"),
    ],
)
def test_note_properties(
    letter, accidental, octave, pitch_class, midi, frequency, name
):
    note = Note(letter, accidental, octave)

    assert note.pitch_class == pitch_class
    assert note.midi_number == midi
    assert note.frequency == pytest.approx(frequency, abs=0.001)
    assert note.name == name
    assert note.full_name == f"{name}{octave}"


def test_default_octave():
    assert Note("C", 0, 4).octave == 4


def test_enharmonic_equivalence():
    sharp = Note("C", 1, 4)
    flat = Note("D", -1, 4)

    assert sharp.pitch_class == flat.pitch_class
    assert sharp.midi_number == flat.midi_number
    assert sharp.frequency == flat.frequency
    assert sharp.name != flat.name
