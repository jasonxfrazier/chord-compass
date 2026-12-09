import pytest

from chord_compass.instrument.fretted.guitar import (
    get_instrument_registry,
    get_tuning_registry,
)
from chord_compass.instrument.fretted.instruments import (
    Instrument,
    InstrumentRegistry,
)
from chord_compass.instrument.fretted.strings import String
from chord_compass.instrument.fretted.tunings import Tuning, TuningRegistry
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


@pytest.fixture
def instrument_registry():
    return get_instrument_registry()


@pytest.mark.parametrize(
    "key, string_count, fret_count, tuning_name",
    [
        ("six_string_19", 6, 19, "Standard"),
        ("six_string_20", 6, 20, "Standard"),
        ("six_string_21", 6, 21, "Standard"),
        ("six_string_22", 6, 22, "Standard"),
        ("six_string_24", 6, 24, "Standard"),
        ("seven_string_22", 7, 22, "Seven String Standard"),
        ("seven_string_24", 7, 24, "Seven String Standard"),
        ("eight_string_24", 8, 24, "Eight String Standard"),
        ("nine_string_24", 9, 24, "Nine String Standard"),
    ],
)
def test_instrument_registry_get(
    instrument_registry,
    key,
    string_count,
    fret_count,
    tuning_name,
):
    instrument = instrument_registry.get(key)

    assert isinstance(instrument, Instrument)
    assert instrument.string_count == string_count
    assert instrument.fret_count == fret_count
    assert instrument.tuning.name == tuning_name
    assert len(instrument.strings) == string_count


def test_instrument_registry_tuning_override(instrument_registry):
    instrument = instrument_registry.get(
        "six_string_22",
        tuning="drop_d",
    )

    assert instrument.tuning.name == "Drop D"
    assert instrument.string_at(6).open_note.full_name == "D2"


def test_instrument_registry_custom_tuning(instrument_registry):
    tuning = Tuning(
        name="Custom",
        notes=tuple(
            Note.from_string(value) for value in ("D2", "G2", "D3", "G3", "B3", "D4")
        ),
    )

    instrument = instrument_registry.get(
        "six_string_22",
        tuning=tuning,
    )

    assert instrument.tuning is tuning
    assert instrument.string_at(6).open_note.full_name == "D2"
    assert instrument.string_at(1).open_note.full_name == "D4"


def test_instrument_registry_incompatible_tuning(instrument_registry):
    with pytest.raises(
        ValueError,
        match="Tuning does not match instrument string count",
    ):
        instrument_registry.get(
            "seven_string_24",
            tuning="standard",
        )


def test_instrument_registry_unknown_key(instrument_registry):
    with pytest.raises(KeyError):
        instrument_registry.get("nonexistent_instrument")


def test_instrument_registry_unknown_tuning(instrument_registry):
    with pytest.raises(KeyError):
        instrument_registry.get(
            "six_string_22",
            tuning="nonexistent_tuning",
        )


@pytest.mark.parametrize("string_count", [6, 7, 8, 9])
def test_instrument_registry_by_string_count(
    instrument_registry,
    string_count,
):
    keys = instrument_registry.by_string_count(string_count)

    assert len(keys) > 0
    assert all(
        instrument_registry.get(key).string_count == string_count for key in keys
    )

    assert keys == tuple(
        key
        for key in instrument_registry.keys
        if instrument_registry.get(key).string_count == string_count
    )


def test_instrument_registry_no_matching_string_count(
    instrument_registry,
):
    assert instrument_registry.by_string_count(100) == ()


def test_instrument_registry_new_instances(instrument_registry):
    first = instrument_registry.get("six_string_22")
    second = instrument_registry.get("six_string_22")

    assert first is not second
    assert first.tuning is second.tuning

    for left, right in zip(first.strings, second.strings, strict=True):
        assert left is not right


def test_instrument_registry_custom_file(tmp_path):
    tuning_path = tmp_path / "tunings.yaml"
    instrument_path = tmp_path / "instruments.yaml"

    tuning_path.write_text(
        """
standard:
  name: "Standard Bass"
  notes: ["E1", "A1", "D2", "G2"]
""",
        encoding="utf-8",
    )

    instrument_path.write_text(
        """
custom_bass:
  name: "Custom Bass"
  string_count: 4
  fret_count: 20
  default_tuning: "standard"
""",
        encoding="utf-8",
    )

    registry = InstrumentRegistry(
        instrument_path,
        TuningRegistry(tuning_path),
    )

    instrument = registry.get("custom_bass")

    assert registry.keys == ("custom_bass",)
    assert instrument.name == "Custom Bass"
    assert instrument.string_count == 4
    assert instrument.fret_count == 20
    assert instrument.tuning.name == "Standard Bass"
    assert instrument.string_at(4).open_note.full_name == "E1"


def test_instrument_registry_all_configurations(instrument_registry):
    for key in instrument_registry.keys:
        instrument = instrument_registry.get(key)

        assert instrument.string_count > 0
        assert instrument.fret_count > 0
        assert instrument.string_count == instrument.tuning.string_count
        assert len(instrument.strings) == instrument.string_count

        assert key in instrument_registry.by_string_count(instrument.string_count)
