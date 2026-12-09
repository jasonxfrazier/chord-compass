import pytest

from chord_compass.instrument.fretted.fretboard import Fretboard
from chord_compass.instrument.fretted.guitar import (
    get_caged_registry,
    get_instrument_registry,
)
from chord_compass.instrument.fretted.voicings import ChordVoicing
from chord_compass.shapes.shapes import Shape, ShapePosition, ShapeRegistry
from chord_compass.theory.chords import Chord, ChordRegistry
from chord_compass.theory.notes import Note


@pytest.fixture
def registry():
    return get_caged_registry()


@pytest.fixture
def fretboard():
    instrument = get_instrument_registry().get("six_string_22")
    return Fretboard(instrument)


@pytest.fixture
def major_formula():
    return ChordRegistry().get("major")


# CAGED registry tests


def test_caged_registry(registry):
    assert isinstance(registry, ShapeRegistry)


def test_caged_keys(registry):
    assert registry.keys == (
        "c_major",
        "a_major",
        "g_major",
        "e_major",
        "d_major",
    )


def test_caged_shape_count(registry):
    assert len(registry.shapes) == 5
    assert all(isinstance(shape, Shape) for shape in registry.shapes)


@pytest.mark.parametrize("letter", ["C", "A", "G", "E", "D"])
def test_caged_aliases(registry, letter):
    shape = registry.get(f"{letter.lower()}_major")

    assert registry.get(f"{letter} Shape") is shape
    assert registry.get(f"{letter} Major Shape") is shape


# CAGED geometry tests


@pytest.mark.parametrize(
    "key, expected_frets",
    [
        ("c_major", (None, 3, 2, 0, 1, 0)),
        ("a_major", (None, 0, 2, 2, 2, 0)),
        ("g_major", (3, 2, 0, 0, 0, 3)),
        ("e_major", (0, 2, 2, 1, 0, 0)),
        ("d_major", (None, None, 0, 2, 3, 2)),
    ],
)
def test_caged_fret_patterns(registry, key, expected_frets):
    shape = registry.get(key)

    offsets = {
        position.string_number: position.fret_offset for position in shape.positions
    }

    actual = tuple(offsets.get(number) for number in range(6, 0, -1))

    assert actual == expected_frets


@pytest.mark.parametrize(
    "key, expected_count, expected_span",
    [
        ("c_major", 5, 3),
        ("a_major", 5, 2),
        ("g_major", 6, 3),
        ("e_major", 6, 2),
        ("d_major", 4, 3),
    ],
)
def test_caged_dimensions(registry, key, expected_count, expected_span):
    shape = registry.get(key)

    assert shape.position_count == expected_count
    assert shape.string_count == expected_count
    assert shape.fret_span == expected_span


# CAGED harmonic tests


@pytest.mark.parametrize(
    "key, root",
    [
        ("c_major", "C4"),
        ("a_major", "A4"),
        ("g_major", "G4"),
        ("e_major", "E4"),
        ("d_major", "D4"),
    ],
)
def test_caged_open_chords(registry, fretboard, major_formula, key, root):
    shape = registry.get(key)
    chord = Chord(Note.from_string(root), major_formula)
    voicing = shape.to_voicing(fretboard, 0)

    analysis = ChordVoicing(chord, voicing)

    assert analysis.is_exact
    assert analysis.has_root
    assert analysis.inversion == 0


@pytest.mark.parametrize(
    "key, anchor_fret",
    [
        ("c_major", 0),
        ("a_major", 3),
        ("g_major", 5),
        ("e_major", 8),
        ("d_major", 10),
    ],
)
def test_caged_c_major_across_neck(
    registry, fretboard, major_formula, key, anchor_fret
):
    chord = Chord(Note("C", 0, 4), major_formula)
    shape = registry.get(key)
    voicing = shape.to_voicing(fretboard, anchor_fret)

    analysis = ChordVoicing(chord, voicing)

    assert analysis.is_exact
    assert analysis.inversion == 0
    assert voicing.unique_pitch_classes == frozenset({0, 4, 7})


@pytest.mark.parametrize(
    "key, root_pitch_class",
    [
        ("c_major", 0),
        ("a_major", 9),
        ("g_major", 7),
        ("e_major", 4),
        ("d_major", 2),
    ],
)
@pytest.mark.parametrize("anchor_fret", range(12))
def test_caged_all_transpositions(
    registry, fretboard, key, root_pitch_class, anchor_fret
):
    shape = registry.get(key)
    voicing = shape.to_voicing(fretboard, anchor_fret)

    root = (root_pitch_class + anchor_fret) % 12

    expected = frozenset((root + interval) % 12 for interval in (0, 4, 7))

    assert voicing.unique_pitch_classes == expected
    assert voicing.bass.pitch_class == root


@pytest.mark.parametrize(
    "key",
    ["c_major", "a_major", "g_major", "e_major", "d_major"],
)
def test_caged_octave_repetition(registry, fretboard, key):
    shape = registry.get(key)

    original = shape.to_voicing(fretboard, 0)
    octave = shape.to_voicing(fretboard, 12)

    assert original.pitch_classes == octave.pitch_classes
    assert octave.midi_numbers == tuple(midi + 12 for midi in original.midi_numbers)


# CAGED boundary tests


@pytest.mark.parametrize(
    "key",
    ["c_major", "a_major", "g_major", "e_major", "d_major"],
)
def test_caged_fretboard_boundary(registry, fretboard, key):
    shape = registry.get(key)

    max_offset = max(position.fret_offset for position in shape.positions)

    last_anchor = fretboard.instrument.fret_count - max_offset

    assert shape.place(fretboard, last_anchor)

    with pytest.raises(ValueError, match="Invalid fret"):
        shape.place(fretboard, last_anchor + 1)


# CAGED root metadata tests


@pytest.mark.parametrize(
    "key, string_number, fret_offset",
    [
        ("c_major", 5, 3),
        ("a_major", 5, 0),
        ("g_major", 6, 3),
        ("e_major", 6, 0),
        ("d_major", 4, 0),
    ],
)
def test_caged_root_position(registry, key, string_number, fret_offset):
    shape = registry.get(key)

    assert shape.root_position == ShapePosition(
        string_number,
        fret_offset,
    )
    assert shape.root_position in shape.positions


@pytest.mark.parametrize(
    "key, expected_pitch_class",
    [
        ("c_major", 0),
        ("a_major", 9),
        ("g_major", 7),
        ("e_major", 4),
        ("d_major", 2),
    ],
)
@pytest.mark.parametrize("anchor_fret", range(12))
def test_caged_root_transposition(
    registry, fretboard, key, expected_pitch_class, anchor_fret
):
    shape = registry.get(key)
    root = shape.root_position

    assert root is not None

    position = fretboard.position_at(
        root.string_number,
        anchor_fret + root.fret_offset,
    )

    voicing = shape.to_voicing(fretboard, anchor_fret)

    assert position.pitch_class == (expected_pitch_class + anchor_fret) % 12

    assert position in voicing.positions
    assert position == voicing.bass

@pytest.mark.parametrize(
    "key, expected",
    [
        ("c_major", (0, 12)),
        ("a_major", (3, 15)),
        ("g_major", (5, 17)),
        ("e_major", (8, 20)),
        ("d_major", (10,)),
    ],
)
def test_caged_find_c_major_anchors(
    registry, fretboard, key, expected
):
    shape = registry.get(key)

    assert shape.find_anchor_frets(
        fretboard, Note("C", 0, 4)
    ) == expected


@pytest.mark.parametrize(
    "key",
    ["c_major", "a_major", "g_major", "e_major", "d_major"],
)
@pytest.mark.parametrize(
    "root",
    [
        "C4",
        "C#4",
        "D4",
        "D#4",
        "E4",
        "F4",
        "F#4",
        "G4",
        "G#4",
        "A4",
        "A#4",
        "B4",
    ],
)
def test_caged_automatic_placement(
    registry, fretboard, major_formula, key, root
):
    note = Note.from_string(root)
    chord = Chord(note, major_formula)
    shape = registry.get(key)

    anchors = shape.find_anchor_frets(fretboard, note)

    assert anchors

    for anchor in anchors:
        voicing = shape.to_voicing(fretboard, anchor)
        analysis = ChordVoicing(chord, voicing)

        assert analysis.is_exact
        assert analysis.has_root
        assert analysis.inversion == 0


@pytest.mark.parametrize(
    "key",
    ["c_major", "a_major", "g_major", "e_major", "d_major"],
)
def test_caged_anchor_search_exhaustive(
    registry, fretboard, major_formula, key
):
    shape = registry.get(key)

    for root in (
        "C4",
        "C#4",
        "D4",
        "D#4",
        "E4",
        "F4",
        "F#4",
        "G4",
        "G#4",
        "A4",
        "A#4",
        "B4",
    ):
        note = Note.from_string(root)
        chord = Chord(note, major_formula)

        expected = tuple(
            anchor
            for anchor in shape.valid_anchor_frets(fretboard)
            if ChordVoicing(
                chord,
                shape.to_voicing(fretboard, anchor),
            ).is_exact
        )

        assert shape.find_anchor_frets(
            fretboard, note
        ) == expected