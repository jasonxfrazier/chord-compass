import pytest

from chord_compass.theory.intervals import Interval
from chord_compass.theory.notes import Note


@pytest.mark.parametrize(
    "number, quality, direction, semitones, steps, symbol, name",
    [
        (1, "perfect", 1, 0, 0, "P1", "Perfect Unison"),
        (2, "minor", 1, 1, 1, "m2", "Minor Second"),
        (2, "major", 1, 2, 1, "M2", "Major Second"),
        (3, "minor", 1, 3, 2, "m3", "Minor Third"),
        (3, "major", 1, 4, 2, "M3", "Major Third"),
        (4, "perfect", 1, 5, 3, "P4", "Perfect Fourth"),
        (4, "augmented", 1, 6, 3, "A4", "Augmented Fourth"),
        (5, "diminished", 1, 6, 4, "d5", "Diminished Fifth"),
        (5, "perfect", 1, 7, 4, "P5", "Perfect Fifth"),
        (6, "minor", 1, 8, 5, "m6", "Minor Sixth"),
        (6, "major", 1, 9, 5, "M6", "Major Sixth"),
        (7, "minor", 1, 10, 6, "m7", "Minor Seventh"),
        (7, "major", 1, 11, 6, "M7", "Major Seventh"),
        (8, "perfect", 1, 12, 7, "P8", "Perfect Octave"),
        (9, "major", 1, 14, 8, "M9", "Major Ninth"),
        (3, "major", -1, -4, -2, "M3", "Major Third"),
        (5, "perfect", -1, -7, -4, "P5", "Perfect Fifth"),
    ],
)
def test_interval_properties(
    number, quality, direction, semitones, steps, symbol, name
):
    interval = Interval(number, quality, direction)

    assert interval.semitones == semitones
    assert interval.diatonic_steps == steps
    assert interval.symbol == symbol
    assert interval.name == name


@pytest.mark.parametrize(
    "number, simple_number, octave_span, baseline",
    [
        (1, 1, 0, 0),
        (3, 3, 0, 4),
        (5, 5, 0, 7),
        (7, 7, 0, 11),
        (8, 1, 1, 12),
        (9, 2, 1, 14),
        (11, 4, 1, 17),
        (13, 6, 1, 21),
        (15, 1, 2, 24),
    ],
)
def test_compound_intervals(number, simple_number, octave_span, baseline):
    quality = "perfect" if simple_number in (1, 4, 5) else "major"
    interval = Interval(number, quality)

    assert interval.simple_number == simple_number
    assert interval.octave_span == octave_span
    assert interval.baseline == baseline


@pytest.mark.parametrize(
    "note1, note2, number, quality, direction",
    [
        (Note("C", 0, 4), Note("C", 0, 4), 1, "perfect", 1),
        (Note("C", 0, 4), Note("C", 1, 4), 1, "augmented", 1),
        (Note("C", 1, 4), Note("C", 0, 4), 1, "augmented", -1),
        (Note("C", 0, 4), Note("E", 0, 4), 3, "major", 1),
        (Note("C", 0, 4), Note("E", -1, 4), 3, "minor", 1),
        (Note("C", 0, 4), Note("F", 1, 4), 4, "augmented", 1),
        (Note("C", 0, 4), Note("G", -1, 4), 5, "diminished", 1),
        (Note("C", 0, 4), Note("G", 0, 4), 5, "perfect", 1),
        (Note("E", 0, 4), Note("C", 0, 4), 3, "major", -1),
        (Note("C", 0, 4), Note("C", 0, 5), 8, "perfect", 1),
        (Note("C", 0, 4), Note("D", 0, 5), 9, "major", 1),
        (Note("D", 0, 5), Note("C", 0, 4), 9, "major", -1),
        (Note("B", 0, 4), Note("C", 0, 5), 2, "minor", 1),
        (Note("C", 1, 4), Note("D", -1, 4), 2, "diminished", 1),
    ],
)
def test_from_notes(note1, note2, number, quality, direction):
    interval = Interval.from_notes(note1, note2)

    assert interval.number == number
    assert interval.quality == quality
    assert interval.direction == direction
    assert interval.semitones == note2.midi_number - note1.midi_number

@pytest.mark.parametrize(
    "symbol, number, quality, direction, semitones",
    [
        ("P1", 1, "perfect", 1, 0),
        ("M2", 2, "major", 1, 2),
        ("m3", 3, "minor", 1, 3),
        ("M3", 3, "major", 1, 4),
        ("A4", 4, "augmented", 1, 6),
        ("d5", 5, "diminished", 1, 6),
        ("P8", 8, "perfect", 1, 12),
        ("M9", 9, "major", 1, 14),
        ("M13", 13, "major", 1, 21),
        ("P15", 15, "perfect", 1, 24),
        ("M3", 3, "major", -1, -4),
    ],
)
def test_from_symbol(symbol, number, quality, direction, semitones):
    interval = Interval.from_symbol(symbol, direction)

    assert interval.number == number
    assert interval.quality == quality
    assert interval.direction == direction
    assert interval.semitones == semitones
    assert interval.symbol == symbol
    
def test_unsupported_interval_quality():
    with pytest.raises(ValueError, match="Unsupported interval quality"):
        Interval.from_notes(Note("C", -1, 4), Note("G", 1, 4))


def test_default_direction():
    assert Interval(3, "major").direction == 1
