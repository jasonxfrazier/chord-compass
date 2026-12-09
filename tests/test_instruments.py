import pytest

from chord_compass.instrument.fretted.guitar import get_tuning_registry
from chord_compass.instrument.fretted.instruments import Instrument
from chord_compass.instrument.fretted.strings import String
from chord_compass.instrument.fretted.tunings import Tuning
from chord_compass.theory.notes import Note


@pytest.fixture
def registry():
    return get_tuning_registry()


@pytest.fixture
def guitar(registry):
    return Instrument(
        name="Six String Guitar",
        string_count=6,
        fret_count=22,
        tuning=registry.get("standard"),
    )


def test_instrument_attributes(guitar):
    assert guitar.name == "Six String Guitar"
    assert guitar.string_count == 6
    assert guitar.fret_count == 22
    assert guitar.tuning.name == "Standard"


def test_instrument_strings(guitar):
    assert len(guitar.strings) == guitar.string_count
    assert all(isinstance(string, String) for string in guitar.strings)
    assert all(string.fret_count == 22 for string in guitar.strings)


def test_instrument_string_order(guitar):
    assert tuple(string.number for string in guitar.strings) == (6, 5, 4, 3, 2, 1)

    assert tuple(string.open_note.full_name for string in guitar.strings) == (
        "E2",
        "A2",
        "D3",
        "G3",
        "B3",
        "E4",
    )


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
def test_instrument_string_at(guitar, string_number, expected_note):
    string = guitar.string_at(string_number)

    assert string.number == string_number
    assert string.open_note.full_name == expected_note
    assert string is guitar.strings[-string_number]


@pytest.mark.parametrize("string_number", [-1, 0, 7, 100])
def test_instrument_invalid_string(guitar, string_number):
    with pytest.raises(ValueError, match="Invalid string number"):
        guitar.string_at(string_number)


@pytest.mark.parametrize(
    "string_count, fret_count, tuning_key",
    [
        (6, 22, "standard"),
        (6, 24, "drop_d"),
        (7, 24, "seven_string_standard"),
        (8, 24, "eight_string_standard"),
        (9, 24, "nine_string_standard"),
    ],
)
def test_instrument_configurations(registry, string_count, fret_count, tuning_key):
    tuning = registry.get(tuning_key)

    instrument = Instrument(
        name="Custom Guitar",
        string_count=string_count,
        fret_count=fret_count,
        tuning=tuning,
    )

    assert instrument.string_count == string_count
    assert instrument.fret_count == fret_count
    assert instrument.tuning is tuning
    assert len(instrument.strings) == string_count

    for string in instrument.strings:
        assert string.fret_count == fret_count
        assert string.open_note is tuning.note_at(string.number)


def test_instrument_incompatible_tuning(registry):
    with pytest.raises(
        ValueError,
        match="Tuning does not match instrument string count",
    ):
        Instrument(
            name="Seven String Guitar",
            string_count=7,
            fret_count=24,
            tuning=registry.get("standard"),
        )


def test_instrument_string_pitch(guitar):
    string = guitar.string_at(6)

    assert string.midi_number_at(0) == 40
    assert string.midi_number_at(12) == 52
    assert string.midi_number_at(22) == 62


def test_instrument_bass():
    tuning = Tuning(
        name="Standard Bass",
        notes=tuple(Note.from_string(value) for value in ("E1", "A1", "D2", "G2")),
    )

    bass = Instrument(
        name="Four String Bass",
        string_count=4,
        fret_count=20,
        tuning=tuning,
    )

    assert bass.string_count == 4
    assert bass.string_at(4).open_note.full_name == "E1"
    assert bass.string_at(1).open_note.full_name == "G2"
    assert bass.string_at(4).midi_number_at(12) == 40


def test_instrument_reentrant_tuning():
    tuning = Tuning(
        name="Standard Ukulele",
        notes=tuple(Note.from_string(value) for value in ("G4", "C4", "E4", "A4")),
    )

    instrument = Instrument(
        name="Ukulele",
        string_count=4,
        fret_count=15,
        tuning=tuning,
    )

    assert tuple(string.open_note.midi_number for string in instrument.strings) == (
        67,
        60,
        64,
        69,
    )
