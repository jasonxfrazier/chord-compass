import pytest

from chord_compass.theory.intervals import Interval
from chord_compass.theory.notes import Note
from chord_compass.theory.scales import Scale, ScaleFormula, ScaleRegistry


@pytest.mark.parametrize(
    "name, symbols, semitones, steps",
    [
        (
            "Major",
            ("P1", "M2", "M3", "P4", "P5", "M6", "M7"),
            (0, 2, 4, 5, 7, 9, 11),
            (2, 2, 1, 2, 2, 2, 1),
        ),
        (
            "Natural Minor",
            ("P1", "M2", "m3", "P4", "P5", "m6", "m7"),
            (0, 2, 3, 5, 7, 8, 10),
            (2, 1, 2, 2, 1, 2, 2),
        ),
        (
            "Harmonic Minor",
            ("P1", "M2", "m3", "P4", "P5", "m6", "M7"),
            (0, 2, 3, 5, 7, 8, 11),
            (2, 1, 2, 2, 1, 3, 1),
        ),
        (
            "Major Pentatonic",
            ("P1", "M2", "M3", "P5", "M6"),
            (0, 2, 4, 7, 9),
            (2, 2, 3, 2, 3),
        ),
        (
            "Minor Blues",
            ("P1", "m3", "P4", "d5", "P5", "m7"),
            (0, 3, 5, 6, 7, 10),
            (3, 2, 1, 1, 3, 2),
        ),
    ],
)
def test_scale_formula(name, symbols, semitones, steps):
    intervals = tuple(Interval.from_symbol(symbol) for symbol in symbols)

    formula = ScaleFormula(name, intervals)

    assert formula.name == name
    assert formula.intervals == intervals
    assert formula.degree_count == len(symbols)
    assert formula.semitones == semitones
    assert formula.steps == steps
    assert sum(formula.steps) == 12


@pytest.fixture
def registry():
    return ScaleRegistry()


@pytest.mark.parametrize(
    "name",
    [
        "major",
        "Major",
        "MAJOR",
        "Ionian",
        "ionian",
        "  major  ",
    ],
)
def test_registry_lookup(registry, name):
    assert registry.get(name) is registry.get("major")


@pytest.mark.parametrize(
    "root, formula_key, expected_name, expected_notes",
    [
        (
            Note("C", 0, 4),
            "major",
            "C Major",
            ("C4", "D4", "E4", "F4", "G4", "A4", "B4"),
        ),
        (
            Note("G", 0, 4),
            "major",
            "G Major",
            ("G4", "A4", "B4", "C5", "D5", "E5", "F#5"),
        ),
        (
            Note("F", 0, 4),
            "major",
            "F Major",
            ("F4", "G4", "A4", "Bb4", "C5", "D5", "E5"),
        ),
        (
            Note("A", 0, 4),
            "natural_minor",
            "A Natural Minor",
            ("A4", "B4", "C5", "D5", "E5", "F5", "G5"),
        ),
        (
            Note("A", 0, 4),
            "harmonic_minor",
            "A Harmonic Minor",
            ("A4", "B4", "C5", "D5", "E5", "F5", "G#5"),
        ),
        (
            Note("C", 0, 4),
            "major_pentatonic",
            "C Major Pentatonic",
            ("C4", "D4", "E4", "G4", "A4"),
        ),
        (
            Note("A", 0, 4),
            "minor_blues",
            "A Minor Blues",
            ("A4", "C5", "D5", "Eb5", "E5", "G5"),
        ),
        (
            Note("B", -1, 4),
            "major",
            "Bb Major",
            ("Bb4", "C5", "D5", "Eb5", "F5", "G5", "A5"),
        ),
    ],
)
def test_scale(registry, root, formula_key, expected_name, expected_notes):
    formula = registry.get(formula_key)
    scale = Scale(root, formula)

    assert scale.name == expected_name
    assert scale.degree_count == len(expected_notes)
    assert tuple(note.full_name for note in scale.notes) == expected_notes

    assert scale.pitch_classes == tuple(
        (root.pitch_class + semitones) % 12 for semitones in formula.semitones
    )


def test_scale_octave_independence(registry):
    formula = registry.get("major")

    lower = Scale(Note("C", 0, 3), formula)
    upper = Scale(Note("C", 0, 4), formula)

    assert lower.pitch_classes == upper.pitch_classes
    assert lower.name == upper.name

    assert all(
        high.midi_number - low.midi_number == 12
        for low, high in zip(lower.notes, upper.notes, strict=True)
    )


def test_scale_all_formulas(registry):
    root = Note("C", 0, 4)

    for formula in registry.formulas:
        scale = Scale(root, formula)

        assert len(scale.notes) == formula.degree_count
        assert scale.pitch_classes == formula.semitones


def test_registry_aliases(registry):
    assert registry.get("Aeolian") is registry.get("natural_minor")
    assert registry.get("Minor") is registry.get("natural_minor")
    assert registry.get("Jazz Minor") is registry.get("melodic_minor")


def test_registry_keys(registry):
    assert "major" in registry.keys
    assert "natural_minor" in registry.keys
    assert "minor_pentatonic" in registry.keys


def test_registry_formulas(registry):
    assert len(registry.formulas) == len(registry.keys)
    assert all(isinstance(formula, ScaleFormula) for formula in registry.formulas)


def test_registry_major_formula(registry):
    formula = registry.get("major")

    assert formula.name == "Major"
    assert formula.degree_count == 7
    assert formula.semitones == (0, 2, 4, 5, 7, 9, 11)


def test_registry_unknown_scale(registry):
    with pytest.raises(KeyError):
        registry.get("nonexistent_scale")


def test_registry_custom_config(tmp_path):
    path = tmp_path / "scales.yaml"

    path.write_text(
        """
custom:
  name: Custom Scale
  aliases: [Custom]
  intervals: [P1, M3, P5]
""",
        encoding="utf-8",
    )

    registry = ScaleRegistry(path)

    assert registry.keys == ("custom",)
    assert registry.get("Custom").semitones == (0, 4, 7)


def test_registry_all_formulas(registry):
    for formula in registry.formulas:
        assert formula.semitones[0] == 0
        assert all(step > 0 for step in formula.steps)
        assert sum(formula.steps) == 12


def test_scale_formula_aliases():
    formula = ScaleFormula(
        name="Major",
        intervals=(Interval.from_symbol("P1"),),
        aliases=("Ionian", "Diatonic Major"),
    )

    assert formula.aliases == ("Ionian", "Diatonic Major")


def test_scale_formula_default_aliases():
    formula = ScaleFormula(
        name="Major",
        intervals=(Interval.from_symbol("P1"),),
    )

    assert formula.aliases == ()


@pytest.mark.parametrize(
    "root, expected",
    [
        ("C4", (0, 2, 4, 5, 7, 9, 11)),
        ("G#4", (8, 10, 0, 1, 3, 5, 7)),
        ("D#4", (3, 5, 7, 8, 10, 0, 2)),
        ("Cb4", (11, 1, 3, 4, 6, 8, 10)),
        ("Fb4", (4, 6, 8, 9, 11, 1, 3)),
    ],
)
def test_scale_pitch_classes_independent_of_spelling(root, expected):
    scale = Scale(
        Note.from_string(root),
        ScaleRegistry().get("major"),
    )

    assert scale.pitch_classes == expected


def test_scale_unsupported_accidental():
    scale = Scale(
        Note("G", 1, 4),
        ScaleRegistry().get("major"),
    )

    with pytest.raises(ValueError, match="Unsupported accidental"):
        _ = scale.notes

    assert scale.pitch_classes == (8, 10, 0, 1, 3, 5, 7)


def test_scale_enharmonic_pitch_classes():
    formula = ScaleRegistry().get("major")

    sharp = Scale(Note("G", 1, 4), formula)
    flat = Scale(Note("A", -1, 4), formula)

    assert sharp.pitch_classes == flat.pitch_classes


@pytest.mark.parametrize("octave", range(-1, 10))
def test_scale_pitch_classes_ignore_octave(octave):
    scale = Scale(
        Note("C", 0, octave),
        ScaleRegistry().get("major"),
    )

    assert scale.pitch_classes == (0, 2, 4, 5, 7, 9, 11)


@pytest.mark.parametrize("letter", "ABCDEFG")
@pytest.mark.parametrize("accidental", [-1, 0, 1])
def test_all_scale_formulas_all_root_spellings(letter, accidental):
    registry = ScaleRegistry()
    root = Note(letter, accidental, 4)

    for formula in registry.formulas:
        scale = Scale(root, formula)
        pitch_classes = scale.pitch_classes

        assert len(pitch_classes) == formula.degree_count
        assert pitch_classes[0] == root.pitch_class
        assert all(0 <= pc <= 11 for pc in pitch_classes)
        assert len(set(pitch_classes)) == len(pitch_classes)
