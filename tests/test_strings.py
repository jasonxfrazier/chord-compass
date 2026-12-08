import pytest

from chord_compass.instrument.fretted.strings import String
from chord_compass.theory.notes import Note


@pytest.fixture
def string():
    return String(
        number=6,
        open_note=Note("E", 0, 2),
        fret_count=22,
    )


def test_string_attributes(string):
    assert string.number == 6
    assert string.open_note.full_name == "E2"
    assert string.fret_count == 22


def test_string_frets(string):
    assert string.frets == range(23)
    assert len(string.frets) == 23


@pytest.mark.parametrize(
    "fret, expected_midi, expected_pitch_class",
    [
        (0, 40, 4),
        (1, 41, 5),
        (2, 42, 6),
        (3, 43, 7),
        (5, 45, 9),
        (7, 47, 11),
        (8, 48, 0),
        (12, 52, 4),
        (22, 62, 2),
    ],
)
def test_string_pitch(string, fret, expected_midi, expected_pitch_class):
    assert string.midi_number_at(fret) == expected_midi
    assert string.pitch_class_at(fret) == expected_pitch_class


@pytest.mark.parametrize("fret", [-1, 23, 100])
def test_string_invalid_fret(string, fret):
    with pytest.raises(ValueError, match="Invalid fret"):
        string.midi_number_at(fret)

    with pytest.raises(ValueError, match="Invalid fret"):
        string.pitch_class_at(fret)


def test_string_octave(string):
    for fret in range(string.fret_count - 11):
        assert string.midi_number_at(fret + 12) == string.midi_number_at(fret) + 12

        assert string.pitch_class_at(fret + 12) == string.pitch_class_at(fret)


@pytest.mark.parametrize(
    "open_note, expected_midi",
    [
        (Note("E", 0, 1), 28),
        (Note("B", 0, 1), 35),
        (Note("D", 0, 2), 38),
        (Note("E", -1, 2), 39),
        (Note("F", 1, 2), 42),
        (Note("E", 0, 4), 64),
    ],
)
def test_string_open_note(open_note, expected_midi):
    string = String(1, open_note, 24)

    assert string.midi_number_at(0) == expected_midi
    assert string.pitch_class_at(0) == expected_midi % 12
    assert string.midi_number_at(24) == expected_midi + 24
