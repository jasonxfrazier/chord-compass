import pytest

from chord_compass.theory.intervals import Interval
from chord_compass.theory.notes import Note
from chord_compass.theory.transpose import transpose


@pytest.mark.parametrize(
    "note, interval, expected",
    [
        # Simple intervals
        (Note("C", 0, 4), Interval(1, "perfect"), "C4"),
        (Note("C", 0, 4), Interval(2, "major"), "D4"),
        (Note("C", 0, 4), Interval(3, "major"), "E4"),
        (Note("C", 0, 4), Interval(3, "minor"), "Eb4"),
        (Note("C", 0, 4), Interval(5, "perfect"), "G4"),
        # Enharmonic spelling
        (Note("C", 0, 4), Interval(4, "augmented"), "F#4"),
        (Note("C", 0, 4), Interval(5, "diminished"), "Gb4"),
        # Starting with accidentals
        (Note("F", 1, 4), Interval(3, "major"), "A#4"),
        (Note("B", -1, 4), Interval(3, "minor"), "Db5"),
        # Octave boundaries
        (Note("B", 0, 4), Interval(2, "major"), "C#5"),
        (Note("C", 0, 4), Interval(8, "perfect"), "C5"),
        # Descending intervals
        (Note("C", 0, 4), Interval(5, "perfect", -1), "F3"),
        (Note("C", 0, 4), Interval(3, "major", -1), "Ab3"),
        (Note("C", 0, 4), Interval(2, "minor", -1), "B3"),
        # Compound intervals
        (Note("C", 0, 4), Interval(9, "major"), "D5"),
        (Note("C", 0, 4), Interval(13, "major"), "A5"),
        (Note("C", 0, 4), Interval(15, "perfect"), "C6"),
        (Note("C", 0, 4), Interval(9, "major", -1), "Bb2"),
    ],
)
def test_transpose(note, interval, expected):
    result = transpose(note, interval)

    assert result.full_name == expected
    assert result.midi_number == note.midi_number + interval.semitones


@pytest.mark.parametrize(
    "note, interval",
    [
        # Double sharp required
        (Note("G", 1, 4), Interval(2, "augmented")),
        # Double flat required
        (Note("C", -1, 4), Interval(5, "diminished")),
    ],
)
def test_unsupported_accidental(note, interval):
    with pytest.raises(ValueError, match="Unsupported accidental"):
        transpose(note, interval)


def test_transpose_does_not_modify_original():
    note = Note("C", 0, 4)

    result = transpose(note, Interval(3, "major"))

    assert note.full_name == "C4"
    assert result.full_name == "E4"
    assert result is not note
