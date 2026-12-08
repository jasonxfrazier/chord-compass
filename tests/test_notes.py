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


@pytest.mark.parametrize(
    "value, letter, accidental, octave",
    [
        ("C4", "C", 0, 4),
        ("E2", "E", 0, 2),
        ("F#2", "F", 1, 2),
        ("Bb3", "B", -1, 3),
        ("c4", "C", 0, 4),
        ("f#2", "F", 1, 2),
        ("bb3", "B", -1, 3),
        ("C-1", "C", 0, -1),
        ("G9", "G", 0, 9),
        (" E4 ", "E", 0, 4),
    ],
)
def test_note_from_string(value, letter, accidental, octave):
    note = Note.from_string(value)

    assert note.letter == letter
    assert note.accidental == accidental
    assert note.octave == octave


@pytest.mark.parametrize(
    "value",
    [
        "",
        "C",
        "H4",
        "G##4",
        "Bbb3",
        "C10",
        "C-2",
        "4C",
        "C 4",
        "C#",
        "C♯4",
        "B♭3",
        "C4.5",
        "C04",
    ],
)
def test_note_from_string_invalid(value):
    with pytest.raises(ValueError, match="Invalid note"):
        Note.from_string(value)


@pytest.mark.parametrize("letter", ["A", "B", "C", "D", "E", "F", "G"])
@pytest.mark.parametrize("accidental", [-1, 0, 1])
@pytest.mark.parametrize("octave", range(-1, 10))
def test_note_string_roundtrip(letter, accidental, octave):
    original = Note(letter, accidental, octave)
    parsed = Note.from_string(original.full_name)

    assert parsed.letter == original.letter
    assert parsed.accidental == original.accidental
    assert parsed.octave == original.octave
    assert parsed.midi_number == original.midi_number
    assert parsed.pitch_class == original.pitch_class
    assert parsed.full_name == original.full_name
