import pytest

from chord_compass.instrument.fretted.tunings import Tuning
from chord_compass.theory.notes import Note


@pytest.fixture
def tuning():
    return Tuning(
        name="Standard",
        notes=(
            Note("E", 0, 2),
            Note("A", 0, 2),
            Note("D", 0, 3),
            Note("G", 0, 3),
            Note("B", 0, 3),
            Note("E", 0, 4),
        ),
        aliases=("E Standard",),
    )


def test_tuning_attributes(tuning):
    assert tuning.name == "Standard"
    assert tuning.string_count == 6
    assert tuning.aliases == ("E Standard",)


def test_tuning_midi_numbers(tuning):
    assert tuning.midi_numbers == (40, 45, 50, 55, 59, 64)


def test_tuning_pitch_classes(tuning):
    assert tuning.pitch_classes == (4, 9, 2, 7, 11, 4)


@pytest.mark.parametrize(
    "string_number, expected_note",
    [
        (1, "E4"),
        (2, "B3"),
        (3, "G3"),
        (4, "D3"),
        (5, "A2"),
        (6, "E2"),
    ],
)
def test_tuning_note_at(tuning, string_number, expected_note):
    assert tuning.note_at(string_number).full_name == expected_note


@pytest.mark.parametrize("string_number", [-1, 0, 7, 100])
def test_tuning_invalid_string(tuning, string_number):
    with pytest.raises(ValueError, match="Invalid string number"):
        tuning.note_at(string_number)


def test_tuning_default_aliases():
    tuning = Tuning("Custom", (Note("E", 0, 2),))

    assert tuning.aliases == ()


def test_tuning_bass():
    tuning = Tuning(
        name="Standard Bass",
        notes=(
            Note("E", 0, 1),
            Note("A", 0, 1),
            Note("D", 0, 2),
            Note("G", 0, 2),
        ),
    )

    assert tuning.string_count == 4
    assert tuning.midi_numbers == (28, 33, 38, 43)
    assert tuning.note_at(1).full_name == "G2"
    assert tuning.note_at(4).full_name == "E1"


def test_tuning_seven_string():
    tuning = Tuning(
        name="Seven String Standard",
        notes=(
            Note("B", 0, 1),
            Note("E", 0, 2),
            Note("A", 0, 2),
            Note("D", 0, 3),
            Note("G", 0, 3),
            Note("B", 0, 3),
            Note("E", 0, 4),
        ),
    )

    assert tuning.string_count == 7
    assert tuning.midi_numbers == (35, 40, 45, 50, 55, 59, 64)
    assert tuning.note_at(7).full_name == "B1"


def test_tuning_reentrant():
    tuning = Tuning(
        name="Standard Ukulele",
        notes=(
            Note("G", 0, 4),
            Note("C", 0, 4),
            Note("E", 0, 4),
            Note("A", 0, 4),
        ),
    )

    assert tuning.string_count == 4
    assert tuning.midi_numbers == (67, 60, 64, 69)
    assert tuning.note_at(4).full_name == "G4"
    assert tuning.note_at(1).full_name == "A4"
