import pytest

from chord_compass.instrument.fretted.fretboard import (
    Fretboard,
    FretPosition,
)
from chord_compass.instrument.fretted.guitar import get_instrument_registry
from chord_compass.theory.chords import Chord, ChordRegistry
from chord_compass.theory.notes import Note
from chord_compass.theory.scales import Scale, ScaleRegistry


@pytest.fixture
def registry():
    return get_instrument_registry()


@pytest.fixture
def fretboard(registry):
    return Fretboard(registry.get("six_string_22"))


def test_fret_position():
    position = FretPosition(
        string_number=6,
        fret=5,
        midi_number=45,
    )

    assert position.string_number == 6
    assert position.fret == 5
    assert position.midi_number == 45
    assert position.pitch_class == 9


def test_fret_position_equality():
    assert FretPosition(6, 5, 45) == FretPosition(6, 5, 45)
    assert FretPosition(6, 5, 45) != FretPosition(5, 0, 45)


@pytest.mark.parametrize(
    "string_number, fret, midi_number, pitch_class",
    [
        (6, 0, 40, 4),
        (6, 5, 45, 9),
        (6, 12, 52, 4),
        (6, 22, 62, 2),
        (5, 0, 45, 9),
        (4, 0, 50, 2),
        (3, 0, 55, 7),
        (2, 0, 59, 11),
        (1, 0, 64, 4),
        (1, 22, 86, 2),
    ],
)
def test_fretboard_position_at(
    fretboard, string_number, fret, midi_number, pitch_class
):
    position = fretboard.position_at(string_number, fret)

    assert isinstance(position, FretPosition)
    assert position.string_number == string_number
    assert position.fret == fret
    assert position.midi_number == midi_number
    assert position.pitch_class == pitch_class


@pytest.mark.parametrize("string_number", [-1, 0, 7, 100])
def test_fretboard_invalid_string(fretboard, string_number):
    with pytest.raises(ValueError, match="Invalid string number"):
        fretboard.position_at(string_number, 0)


@pytest.mark.parametrize("fret", [-1, 23, 100])
def test_fretboard_invalid_fret(fretboard, fret):
    with pytest.raises(ValueError, match="Invalid fret"):
        fretboard.position_at(6, fret)


def test_fretboard_position_count(fretboard):
    assert fretboard.position_count == 138
    assert len(fretboard.positions) == 138


def test_fretboard_position_order(fretboard):
    expected = tuple(
        (string_number, fret) for string_number in range(6, 0, -1) for fret in range(23)
    )

    actual = tuple(
        (position.string_number, position.fret) for position in fretboard.positions
    )

    assert actual == expected


def test_fretboard_unique_positions(fretboard):
    assert len(set(fretboard.positions)) == fretboard.position_count


def test_fretboard_all_positions(fretboard):
    for position in fretboard.positions:
        string = fretboard.instrument.string_at(position.string_number)

        assert position.midi_number == string.midi_number_at(position.fret)
        assert position.pitch_class == string.pitch_class_at(position.fret)


def test_fretboard_octaves(fretboard):
    for string in fretboard.instrument.strings:
        for fret in range(string.fret_count - 11):
            lower = fretboard.position_at(string.number, fret)
            upper = fretboard.position_at(string.number, fret + 12)

            assert upper.midi_number == lower.midi_number + 12
            assert upper.pitch_class == lower.pitch_class


@pytest.mark.parametrize(
    "key, expected_count",
    [
        ("six_string_19", 120),
        ("six_string_22", 138),
        ("six_string_24", 150),
        ("seven_string_24", 175),
        ("eight_string_24", 200),
        ("nine_string_24", 225),
    ],
)
def test_fretboard_configurations(registry, key, expected_count):
    fretboard = Fretboard(registry.get(key))

    assert fretboard.position_count == expected_count
    assert len(fretboard.positions) == expected_count


def test_fretboard_alternate_tuning(registry):
    standard = Fretboard(registry.get("six_string_22"))
    drop_d = Fretboard(registry.get("six_string_22", tuning="drop_d"))

    for position in standard.positions:
        alternate = drop_d.position_at(
            position.string_number,
            position.fret,
        )

        difference = -2 if position.string_number == 6 else 0

        assert alternate.midi_number == position.midi_number + difference


def test_fretboard_equivalent_pitches(fretboard):
    first = fretboard.position_at(6, 5)
    second = fretboard.position_at(5, 0)

    assert first.midi_number == second.midi_number
    assert first.pitch_class == second.pitch_class
    assert first != second


def test_find_midi_number(fretboard):
    positions = fretboard.find_midi_number(45)

    assert positions == (
        FretPosition(6, 5, 45),
        FretPosition(5, 0, 45),
    )


def test_find_midi_number_no_matches(fretboard):
    assert fretboard.find_midi_number(0) == ()


@pytest.mark.parametrize("pitch_class", range(12))
def test_find_pitch_class(fretboard, pitch_class):
    positions = fretboard.find_pitch_class(pitch_class)

    assert positions
    assert all(position.pitch_class == pitch_class for position in positions)

    assert positions == tuple(
        position
        for position in fretboard.positions
        if position.midi_number % 12 == pitch_class
    )


def test_find_pitch_classes(fretboard):
    positions = fretboard.find_pitch_classes((0, 4, 7))

    assert positions
    assert {position.pitch_class for position in positions} == {0, 4, 7}

    assert positions == tuple(
        position
        for position in fretboard.positions
        if position.pitch_class in (0, 4, 7)
    )


def test_find_pitch_classes_duplicates(fretboard):
    assert fretboard.find_pitch_classes(
        (0, 4, 7, 0, 4)
    ) == fretboard.find_pitch_classes((0, 4, 7))


def test_find_pitch_classes_empty(fretboard):
    assert fretboard.find_pitch_classes(()) == ()


def test_find_pitch_classes_generator(fretboard):
    targets = (pitch_class for pitch_class in (0, 4, 7))

    assert fretboard.find_pitch_classes(targets) == fretboard.find_pitch_classes(
        (0, 4, 7)
    )


def test_find_note(fretboard):
    positions = fretboard.find_note(Note("E", 0, 4))

    assert positions == fretboard.find_pitch_class(4)
    assert len({position.midi_number for position in positions}) > 1


def test_find_note_match_octave(fretboard):
    positions = fretboard.find_note(
        Note("E", 0, 4),
        match_octave=True,
    )

    assert positions == (
        FretPosition(5, 19, 64),
        FretPosition(4, 14, 64),
        FretPosition(3, 9, 64),
        FretPosition(2, 5, 64),
        FretPosition(1, 0, 64),
    )


@pytest.mark.parametrize("match_octave", [True, False])
def test_find_note_enharmonic(fretboard, match_octave):
    sharp = fretboard.find_note(
        Note("F", 1, 3),
        match_octave=match_octave,
    )

    flat = fretboard.find_note(
        Note("G", -1, 3),
        match_octave=match_octave,
    )

    assert sharp
    assert sharp == flat


@pytest.mark.parametrize(
    "root, formula_key, expected_pitch_classes",
    [
        ("C4", "major", {0, 2, 4, 5, 7, 9, 11}),
        ("A4", "natural_minor", {0, 2, 4, 5, 7, 9, 11}),
        ("A4", "minor_pentatonic", {0, 2, 4, 7, 9}),
        ("G4", "major", {0, 2, 4, 6, 7, 9, 11}),
        ("A4", "minor_blues", {0, 2, 3, 4, 7, 9}),
    ],
)
def test_find_scale(fretboard, root, formula_key, expected_pitch_classes):
    scale = Scale(
        Note.from_string(root),
        ScaleRegistry().get(formula_key),
    )

    positions = fretboard.find_scale(scale)

    assert {position.pitch_class for position in positions} == expected_pitch_classes

    assert positions == fretboard.find_pitch_classes(expected_pitch_classes)


@pytest.mark.parametrize(
    "root, formula_key, expected_pitch_classes",
    [
        ("C4", "major", {0, 4, 7}),
        ("A4", "minor", {0, 4, 9}),
        ("G4", "dominant7", {2, 5, 7, 11}),
        ("D4", "major9", {1, 2, 4, 6, 9}),
        ("C4", "diminished7", {0, 3, 6, 9}),
        ("G#4", "major7", {0, 3, 7, 8}),
    ],
)
def test_find_chord(fretboard, root, formula_key, expected_pitch_classes):
    chord = Chord(
        Note.from_string(root),
        ChordRegistry().get(formula_key),
    )

    positions = fretboard.find_chord(chord)

    assert {position.pitch_class for position in positions} == expected_pitch_classes

    assert positions == fretboard.find_pitch_classes(expected_pitch_classes)


def test_find_chord_alternate_tuning(registry):
    fretboard = Fretboard(registry.get("six_string_22", tuning="drop_d"))

    chord = Chord(
        Note("D", 0, 4),
        ChordRegistry().get("major"),
    )

    positions = fretboard.find_chord(chord)

    assert FretPosition(6, 0, 38) in positions
    assert {position.pitch_class for position in positions} == {2, 6, 9}


def test_find_all_pitch_classes(fretboard):
    assert fretboard.find_pitch_classes(range(12)) == fretboard.positions
