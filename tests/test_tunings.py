import pytest

from chord_compass.instrument.fretted.guitar import get_tuning_registry
from chord_compass.instrument.fretted.tunings import Tuning, TuningRegistry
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


@pytest.fixture
def registry():
    return get_tuning_registry()


@pytest.mark.parametrize(
    "lookup, expected_key",
    [
        ("standard", "standard"),
        ("Standard", "standard"),
        ("STANDARD", "standard"),
        ("  standard  ", "standard"),
        ("E Standard", "standard"),
        ("Half Step Down", "eb_standard"),
        ("Whole Step Down", "d_standard"),
        ("Drop D", "drop_d"),
        ("Drop Db", "drop_csharp"),
        ("Celtic Tuning", "dadgad"),
        ("NST", "new_standard"),
        ("7 String Standard", "seven_string_standard"),
        ("8 String Standard", "eight_string_standard"),
        ("9 String Standard", "nine_string_standard"),
    ],
)
def test_tuning_registry_lookup(registry, lookup, expected_key):
    assert registry.get(lookup) is registry.get(expected_key)


@pytest.mark.parametrize(
    "key, expected_notes",
    [
        (
            "standard",
            ("E2", "A2", "D3", "G3", "B3", "E4"),
        ),
        (
            "drop_d",
            ("D2", "A2", "D3", "G3", "B3", "E4"),
        ),
        (
            "eb_standard",
            ("Eb2", "Ab2", "Db3", "Gb3", "Bb3", "Eb4"),
        ),
        (
            "open_d",
            ("D2", "A2", "D3", "F#3", "A3", "D4"),
        ),
        (
            "dadgad",
            ("D2", "A2", "D3", "G3", "A3", "D4"),
        ),
        (
            "seven_string_standard",
            ("B1", "E2", "A2", "D3", "G3", "B3", "E4"),
        ),
        (
            "eight_string_standard",
            ("F#1", "B1", "E2", "A2", "D3", "G3", "B3", "E4"),
        ),
    ],
)
def test_tuning_registry_notes(registry, key, expected_notes):
    tuning = registry.get(key)

    assert tuple(note.full_name for note in tuning.notes) == expected_notes
    assert tuning.string_count == len(expected_notes)


@pytest.mark.parametrize("string_count", [6, 7, 8, 9])
def test_tuning_registry_by_string_count(registry, string_count):
    tunings = registry.by_string_count(string_count)

    assert len(tunings) > 0
    assert all(tuning.string_count == string_count for tuning in tunings)

    assert tunings == tuple(
        tuning for tuning in registry.tunings if tuning.string_count == string_count
    )


def test_tuning_registry_no_matching_string_count(registry):
    assert registry.by_string_count(100) == ()


def test_tuning_registry_keys(registry):
    assert {
        "standard",
        "drop_d",
        "dadgad",
        "seven_string_standard",
    }.issubset(registry.keys)


def test_tuning_registry_tunings(registry):
    assert len(registry.tunings) == len(registry.keys)
    assert all(isinstance(tuning, Tuning) for tuning in registry.tunings)


def test_tuning_registry_unknown(registry):
    with pytest.raises(KeyError):
        registry.get("nonexistent_tuning")


def test_tuning_registry_custom_file(tmp_path):
    path = tmp_path / "tunings.yaml"

    path.write_text(
        """
custom:
  name: "Custom Tuning"
  aliases: ["Custom"]
  notes: ["G4", "C4", "E4", "A4"]
""",
        encoding="utf-8",
    )

    registry = TuningRegistry(path)
    tuning = registry.get("Custom")

    assert registry.keys == ("custom",)
    assert tuning.name == "Custom Tuning"
    assert tuning.string_count == 4
    assert tuning.midi_numbers == (67, 60, 64, 69)
    assert registry.by_string_count(4) == (tuning,)


def test_tuning_registry_invalid_note(tmp_path):
    path = tmp_path / "tunings.yaml"

    path.write_text(
        """
invalid:
  name: "Invalid Tuning"
  notes: ["E2", "H3"]
""",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Invalid note"):
        TuningRegistry(path)


def test_tuning_registry_all_tunings(registry):
    for key in registry.keys:
        tuning = registry.get(key)

        assert tuning.string_count > 0
        assert registry.get(tuning.name) is tuning
        assert tuning in registry.by_string_count(tuning.string_count)

        for alias in tuning.aliases:
            assert registry.get(alias) is tuning

        for note in tuning.notes:
            assert isinstance(note, Note)
            assert 0 <= note.pitch_class < 12
