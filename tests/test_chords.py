import pytest

from chord_compass.theory.chords import Chord, ChordFormula, ChordRegistry
from chord_compass.theory.intervals import Interval
from chord_compass.theory.notes import Note


@pytest.mark.parametrize(
    "name, suffix, symbols, semitones, pitch_classes",
    [
        (
            "Major",
            "",
            ("P1", "M3", "P5"),
            (0, 4, 7),
            (0, 4, 7),
        ),
        (
            "Minor",
            "m",
            ("P1", "m3", "P5"),
            (0, 3, 7),
            (0, 3, 7),
        ),
        (
            "Diminished",
            "dim",
            ("P1", "m3", "d5"),
            (0, 3, 6),
            (0, 3, 6),
        ),
        (
            "Augmented",
            "aug",
            ("P1", "M3", "A5"),
            (0, 4, 8),
            (0, 4, 8),
        ),
        (
            "Dominant Seventh",
            "7",
            ("P1", "M3", "P5", "m7"),
            (0, 4, 7, 10),
            (0, 4, 7, 10),
        ),
        (
            "Major Seventh",
            "maj7",
            ("P1", "M3", "P5", "M7"),
            (0, 4, 7, 11),
            (0, 4, 7, 11),
        ),
        (
            "Major Ninth",
            "maj9",
            ("P1", "M3", "P5", "M7", "M9"),
            (0, 4, 7, 11, 14),
            (0, 4, 7, 11, 2),
        ),
        (
            "Dominant Thirteenth",
            "13",
            ("P1", "M3", "P5", "m7", "M9", "P11", "M13"),
            (0, 4, 7, 10, 14, 17, 21),
            (0, 4, 7, 10, 2, 5, 9),
        ),
        (
            "Suspended Fourth",
            "sus4",
            ("P1", "P4", "P5"),
            (0, 5, 7),
            (0, 5, 7),
        ),
        (
            "Power Chord",
            "5",
            ("P1", "P5"),
            (0, 7),
            (0, 7),
        ),
    ],
)
def test_chord_formula(name, suffix, symbols, semitones, pitch_classes):
    intervals = tuple(Interval.from_symbol(symbol) for symbol in symbols)

    formula = ChordFormula(name, suffix, intervals)

    assert formula.name == name
    assert formula.suffix == suffix
    assert formula.intervals == intervals
    assert formula.note_count == len(symbols)
    assert formula.semitones == semitones
    assert formula.pitch_classes == pitch_classes


@pytest.fixture
def registry():
    return ChordRegistry()


@pytest.mark.parametrize(
    "lookup, expected_key",
    [
        ("major", "major"),
        ("Major", "major"),
        ("MAJOR", "major"),
        ("  major  ", "major"),
        ("", "major"),
        ("maj", "major"),
        ("M", "major"),
        ("m", "minor"),
        ("min", "minor"),
        ("-", "minor"),
        ("M7", "major7"),
        ("m7", "minor7"),
        ("maj7", "major7"),
        ("Major Seventh", "major7"),
        ("MAJOR SEVENTH", "major7"),
        ("7", "dominant7"),
        ("5", "power"),
        ("6/9", "major69"),
        ("sus", "sus4"),
        ("°", "diminished"),
        ("°7", "diminished7"),
        ("ø7", "half_diminished7"),
        ("7#5", "augmented7"),
        ("7#9", "dominant7sharp9"),
    ],
)
def test_chord_registry_lookup(registry, lookup, expected_key):
    assert registry.get(lookup) is registry.get(expected_key)


@pytest.mark.parametrize(
    "major_symbol, minor_symbol",
    [
        ("M", "m"),
        ("M7", "m7"),
        ("M9", "m9"),
    ],
)
def test_chord_registry_case_sensitivity(registry, major_symbol, minor_symbol):
    assert registry.get(major_symbol) is not registry.get(minor_symbol)


def test_chord_registry_keys(registry):
    assert {"major", "minor", "dominant7", "major13"}.issubset(registry.keys)


def test_chord_registry_formulas(registry):
    assert len(registry.formulas) == len(registry.keys)
    assert all(isinstance(formula, ChordFormula) for formula in registry.formulas)


def test_chord_registry_unknown(registry):
    with pytest.raises(KeyError):
        registry.get("nonexistent_chord")


def test_chord_registry_custom_file(tmp_path):
    path = tmp_path / "chords.yaml"

    path.write_text(
        """
custom:
  name: "Custom Chord"
  suffix: "custom"
  aliases: ["cust"]
  intervals: ["P1", "M3", "M9"]
""",
        encoding="utf-8",
    )

    registry = ChordRegistry(path)

    assert registry.keys == ("custom",)

    formula = registry.get("cust")

    assert formula.name == "Custom Chord"
    assert formula.suffix == "custom"
    assert formula.semitones == (0, 4, 14)
    assert formula.pitch_classes == (0, 4, 2)


def test_chord_registry_all_formulas(registry):
    for formula in registry.formulas:
        assert formula.note_count >= 2
        assert formula.intervals[0].symbol == "P1"
        assert formula.semitones[0] == 0
        assert all(0 <= pitch_class < 12 for pitch_class in formula.pitch_classes)
        assert registry.get(formula.suffix) is formula

        for alias in formula.aliases:
            assert registry.get(alias) is formula


def test_chord_formula_aliases():
    formula = ChordFormula(
        name="Minor",
        suffix="m",
        intervals=tuple(Interval.from_symbol(symbol) for symbol in ("P1", "m3", "P5")),
        aliases=("min", "-"),
    )

    assert formula.aliases == ("min", "-")


def test_chord_formula_default_aliases():
    formula = ChordFormula(
        name="Major",
        suffix="",
        intervals=tuple(Interval.from_symbol(symbol) for symbol in ("P1", "M3", "P5")),
    )

    assert formula.aliases == ()


@pytest.mark.parametrize(
    "root, formula_key, expected_name, expected_symbol, expected_notes",
    [
        (
            Note("C", 0, 4),
            "major",
            "C Major",
            "C",
            ("C4", "E4", "G4"),
        ),
        (
            Note("A", 0, 4),
            "minor",
            "A Minor",
            "Am",
            ("A4", "C5", "E5"),
        ),
        (
            Note("B", -1, 4),
            "major7",
            "Bb Major Seventh",
            "Bbmaj7",
            ("Bb4", "D5", "F5", "A5"),
        ),
        (
            Note("D", 0, 4),
            "major9",
            "D Major Ninth",
            "Dmaj9",
            ("D4", "F#4", "A4", "C#5", "E5"),
        ),
        (
            Note("G", 0, 4),
            "dominant7",
            "G Dominant Seventh",
            "G7",
            ("G4", "B4", "D5", "F5"),
        ),
        (
            Note("C", 0, 4),
            "diminished7",
            "C Diminished Seventh",
            "Cdim7",
            ("C4", "Eb4", "Gb4", "Bbb4"),
        ),
        (
            Note("F", 1, 4),
            "minor7",
            "F# Minor Seventh",
            "F#m7",
            ("F#4", "A4", "C#5", "E5"),
        ),
        (
            Note("C", 0, 4),
            "dominant13",
            "C Dominant Thirteenth",
            "C13",
            ("C4", "E4", "G4", "Bb4", "D5", "F5", "A5"),
        ),
    ],
)
def test_chord(
    registry,
    root,
    formula_key,
    expected_name,
    expected_symbol,
    expected_notes,
):
    chord = Chord(root, registry.get(formula_key))

    assert chord.name == expected_name
    assert chord.symbol == expected_symbol
    assert chord.note_count == len(expected_notes)

    if formula_key == "diminished7":
        with pytest.raises(ValueError, match="Unsupported accidental"):
            _ = chord.notes
    else:
        assert tuple(note.full_name for note in chord.notes) == expected_notes

        assert chord.pitch_classes == tuple(note.pitch_class for note in chord.notes)


def test_chord_octave_independence(registry):
    formula = registry.get("major7")

    lower = Chord(Note("C", 0, 3), formula)
    upper = Chord(Note("C", 0, 4), formula)

    assert lower.name == upper.name
    assert lower.symbol == upper.symbol
    assert lower.pitch_classes == upper.pitch_classes

    assert all(
        high.midi_number - low.midi_number == 12
        for low, high in zip(lower.notes, upper.notes, strict=True)
    )


def test_chord_unsupported_accidental(registry):
    chord = Chord(
        Note("G", 1, 4),
        registry.get("major7"),
    )

    with pytest.raises(ValueError, match="Unsupported accidental"):
        _ = chord.notes

    assert chord.pitch_classes == (8, 0, 3, 7)


def test_chord_all_formulas(registry):
    root = Note("D", 0, 4)

    for formula in registry.formulas:
        chord = Chord(root, formula)

        assert chord.note_count == formula.note_count
        assert len(chord.pitch_classes) == formula.note_count
        assert chord.pitch_classes[0] == root.pitch_class

        assert chord.pitch_classes == tuple(
            (root.pitch_class + semitone) % 12 for semitone in formula.semitones
        )
