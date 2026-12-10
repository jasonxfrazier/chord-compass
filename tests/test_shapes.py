import pytest

from chord_compass.instrument.fretted.fretboard import Fretboard, FretPosition
from chord_compass.instrument.fretted.guitar import get_instrument_registry
from chord_compass.instrument.fretted.regions import FretboardRegion
from chord_compass.instrument.fretted.voicings import Voicing
from chord_compass.shapes.shapes import Shape, ShapePosition, ShapeRegistry
from chord_compass.theory.chords import Chord, ChordRegistry
from chord_compass.theory.notes import Note
from chord_compass.theory.scales import Scale, ScaleRegistry

# Fixtures


@pytest.fixture
def fretboard():
    instrument = get_instrument_registry().get("six_string_22")
    return Fretboard(instrument)


@pytest.fixture
def e_shape():
    return Shape(
        name="E Major Shape",
        positions=(
            ShapePosition(6, 0),
            ShapePosition(5, 2),
            ShapePosition(4, 2),
            ShapePosition(3, 1),
            ShapePosition(2, 0),
            ShapePosition(1, 0),
        ),
    )


@pytest.fixture
def rooted_shape(e_shape):
    return Shape(
        name=e_shape.name,
        positions=e_shape.positions,
        root_position=ShapePosition(6, 0),
    )


@pytest.fixture
def shape_registry(tmp_path):
    path = tmp_path / "shapes.yaml"

    path.write_text(
        """
e_major:
  name: "E Major Shape"
  aliases: ["E Shape"]
  positions:
    - {string_number: 6, fret_offset: 0}
    - {string_number: 5, fret_offset: 2}
    - {string_number: 4, fret_offset: 2}
    - {string_number: 3, fret_offset: 1}
    - {string_number: 2, fret_offset: 0}
    - {string_number: 1, fret_offset: 0}

scale_pattern:
  name: "Scale Pattern"
  positions:
    - {string_number: 6, fret_offset: -2}
    - {string_number: 6, fret_offset: 0}
    - {string_number: 6, fret_offset: 2}
    - {string_number: 5, fret_offset: 0}
""",
        encoding="utf-8",
    )

    return ShapeRegistry(path)


# ShapePosition tests


def test_shape_position():
    position = ShapePosition(6, 2)

    assert position.string_number == 6
    assert position.fret_offset == 2


def test_shape_position_equality():
    assert ShapePosition(6, 2) == ShapePosition(6, 2)
    assert ShapePosition(6, 2) != ShapePosition(5, 2)


# Shape tests


def test_shape_name(e_shape):
    assert e_shape.name == "E Major Shape"


def test_shape_position_count(e_shape):
    assert e_shape.position_count == 6


def test_shape_string_numbers(e_shape):
    assert e_shape.string_numbers == (6, 5, 4, 3, 2, 1)


def test_shape_string_count(e_shape):
    assert e_shape.string_count == 6


def test_shape_fret_span(e_shape):
    assert e_shape.fret_span == 2


def test_shape_position_order():
    shape = Shape(
        "Unordered",
        (
            ShapePosition(1, 2),
            ShapePosition(6, 3),
            ShapePosition(6, 1),
            ShapePosition(3, 0),
        ),
    )

    assert shape.positions == (
        ShapePosition(6, 1),
        ShapePosition(6, 3),
        ShapePosition(3, 0),
        ShapePosition(1, 2),
    )


def test_shape_duplicate_positions():
    shape = Shape(
        "Duplicates",
        (
            ShapePosition(6, 0),
            ShapePosition(6, 0),
            ShapePosition(6, 2),
        ),
    )

    assert shape.position_count == 2
    assert shape.string_count == 1


def test_shape_multiple_positions_per_string():
    shape = Shape(
        "Pattern",
        (
            ShapePosition(6, 0),
            ShapePosition(6, 2),
            ShapePosition(6, 4),
            ShapePosition(5, 0),
            ShapePosition(5, 2),
        ),
    )

    assert shape.position_count == 5
    assert shape.string_count == 2
    assert shape.string_numbers == (6, 5)
    assert shape.fret_span == 4


def test_shape_negative_offsets():
    shape = Shape(
        "Negative Offsets",
        (
            ShapePosition(6, -2),
            ShapePosition(5, 0),
            ShapePosition(4, 2),
        ),
    )

    assert shape.fret_span == 4


def test_shape_empty(fretboard):
    shape = Shape("Empty", ())

    assert shape.positions == ()
    assert shape.position_count == 0
    assert shape.string_numbers == ()
    assert shape.string_count == 0
    assert shape.fret_span == 0
    assert shape.place(fretboard, 0) == ()
    assert shape.to_voicing(fretboard, 0).note_count == 0


def test_shape_single_position():
    shape = Shape("Single", (ShapePosition(6, 3),))

    assert shape.position_count == 1
    assert shape.string_count == 1
    assert shape.fret_span == 0


# Shape placement tests


def test_shape_place_open(e_shape, fretboard):
    assert e_shape.place(fretboard, 0) == (
        FretPosition(6, 0, 40),
        FretPosition(5, 2, 47),
        FretPosition(4, 2, 52),
        FretPosition(3, 1, 56),
        FretPosition(2, 0, 59),
        FretPosition(1, 0, 64),
    )


@pytest.mark.parametrize("anchor_fret", [0, 1, 3, 5, 12, 20])
def test_shape_place_movable(e_shape, fretboard, anchor_fret):
    original = e_shape.place(fretboard, 0)
    moved = e_shape.place(fretboard, anchor_fret)

    for source, target in zip(original, moved, strict=True):
        assert target.string_number == source.string_number
        assert target.fret == source.fret + anchor_fret
        assert target.midi_number == source.midi_number + anchor_fret


def test_shape_place_negative_offsets(fretboard):
    shape = Shape(
        "Negative Offsets",
        (
            ShapePosition(6, -2),
            ShapePosition(5, 0),
            ShapePosition(4, 2),
        ),
    )

    assert shape.place(fretboard, 3) == (
        FretPosition(6, 1, 41),
        FretPosition(5, 3, 48),
        FretPosition(4, 5, 55),
    )


@pytest.mark.parametrize("anchor_fret", [-1, 21, 22, 23])
def test_shape_place_invalid_fret(e_shape, fretboard, anchor_fret):
    with pytest.raises(ValueError, match="Invalid fret"):
        e_shape.place(fretboard, anchor_fret)


def test_shape_place_invalid_string(fretboard):
    shape = Shape("Invalid", (ShapePosition(7, 0),))

    with pytest.raises(ValueError, match="Invalid string number"):
        shape.place(fretboard, 0)


# Shape voicing tests


def test_shape_to_voicing(e_shape, fretboard):
    voicing = e_shape.to_voicing(fretboard, 0)

    assert isinstance(voicing, Voicing)
    assert voicing.positions == e_shape.place(fretboard, 0)
    assert voicing.note_count == 6


@pytest.mark.parametrize(
    "anchor_fret, expected_pitch_classes",
    [
        (0, {4, 8, 11}),
        (1, {0, 5, 9}),
        (3, {2, 7, 11}),
        (5, {1, 4, 9}),
        (12, {4, 8, 11}),
    ],
)
def test_shape_transposed_voicing(
    e_shape, fretboard, anchor_fret, expected_pitch_classes
):
    voicing = e_shape.to_voicing(fretboard, anchor_fret)

    assert voicing.unique_pitch_classes == frozenset(expected_pitch_classes)


def test_shape_to_voicing_multiple_positions(fretboard):
    shape = Shape(
        "Scale Pattern",
        (
            ShapePosition(6, 0),
            ShapePosition(6, 2),
            ShapePosition(5, 0),
        ),
    )

    assert len(shape.place(fretboard, 0)) == 3

    with pytest.raises(
        ValueError,
        match="Multiple positions on the same string",
    ):
        shape.to_voicing(fretboard, 0)


def test_shape_alternate_tuning(e_shape):
    instrument = get_instrument_registry().get(
        "six_string_22",
        tuning="drop_d",
    )

    fretboard = Fretboard(instrument)
    positions = e_shape.place(fretboard, 0)

    assert positions[0] == FretPosition(6, 0, 38)
    assert positions[1] == FretPosition(5, 2, 47)


# Shape root metadata tests


def test_shape_without_root(e_shape):
    assert e_shape.root_position is None


def test_shape_with_root():
    root = ShapePosition(6, 0)

    shape = Shape(
        name="Rooted Shape",
        positions=(
            root,
            ShapePosition(5, 2),
        ),
        root_position=root,
    )

    assert shape.root_position == root
    assert shape.root_position in shape.positions


def test_shape_invalid_root():
    with pytest.raises(
        ValueError,
        match="Root position must exist within the shape",
    ):
        Shape(
            name="Invalid Root",
            positions=(ShapePosition(6, 0),),
            root_position=ShapePosition(5, 2),
        )


def test_shape_empty_with_root():
    with pytest.raises(
        ValueError,
        match="Root position must exist within the shape",
    ):
        Shape(
            name="Empty Shape",
            positions=(),
            root_position=ShapePosition(6, 0),
        )


def test_shape_negative_root_offset():
    root = ShapePosition(6, -2)

    shape = Shape(
        name="Negative Root Offset",
        positions=(
            root,
            ShapePosition(5, 0),
        ),
        root_position=root,
    )

    assert shape.root_position == root


# ShapeRegistry tests


def test_shape_registry_keys(shape_registry):
    assert shape_registry.keys == ("e_major", "scale_pattern")


def test_shape_registry_shapes(shape_registry):
    assert len(shape_registry.shapes) == 2
    assert all(isinstance(shape, Shape) for shape in shape_registry.shapes)


def test_shape_registry_get(shape_registry):
    shape = shape_registry.get("e_major")

    assert isinstance(shape, Shape)
    assert shape.name == "E Major Shape"
    assert shape.position_count == 6


@pytest.mark.parametrize(
    "name",
    [
        "e_major",
        "E_MAJOR",
        "e major",
        "E Major Shape",
        "e_major_shape",
        "E Shape",
        "e_shape",
        "  E Shape  ",
    ],
)
def test_shape_registry_lookup(shape_registry, name):
    assert shape_registry.get(name) is shape_registry.get("e_major")


def test_shape_registry_positions(shape_registry):
    shape = shape_registry.get("e_major")

    assert shape.positions == (
        ShapePosition(6, 0),
        ShapePosition(5, 2),
        ShapePosition(4, 2),
        ShapePosition(3, 1),
        ShapePosition(2, 0),
        ShapePosition(1, 0),
    )


def test_shape_registry_without_aliases(shape_registry):
    shape = shape_registry.get("Scale Pattern")

    assert shape.name == "Scale Pattern"
    assert shape is shape_registry.get("scale_pattern")


def test_shape_registry_multiple_positions(shape_registry):
    shape = shape_registry.get("scale_pattern")

    assert shape.position_count == 4
    assert shape.string_count == 2


def test_shape_registry_negative_offsets(shape_registry):
    shape = shape_registry.get("scale_pattern")

    assert ShapePosition(6, -2) in shape.positions
    assert shape.fret_span == 4


def test_shape_registry_unknown_shape(shape_registry):
    with pytest.raises(KeyError):
        shape_registry.get("nonexistent")


def test_shape_registry_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        ShapeRegistry(tmp_path / "nonexistent.yaml")


def test_shape_registry_empty_catalog(tmp_path):
    path = tmp_path / "empty.yaml"
    path.write_text("{}", encoding="utf-8")

    registry = ShapeRegistry(path)

    assert registry.keys == ()
    assert registry.shapes == ()


def test_shape_registry_place(shape_registry, fretboard):
    shape = shape_registry.get("e_major")

    assert shape.place(fretboard, 1) == (
        FretPosition(6, 1, 41),
        FretPosition(5, 3, 48),
        FretPosition(4, 3, 53),
        FretPosition(3, 2, 57),
        FretPosition(2, 1, 60),
        FretPosition(1, 1, 65),
    )


def test_shape_registry_to_voicing(shape_registry, fretboard):
    shape = shape_registry.get("e_major")
    voicing = shape.to_voicing(fretboard, 1)

    assert isinstance(voicing, Voicing)
    assert voicing.note_count == 6
    assert voicing.unique_pitch_classes == frozenset({0, 5, 9})


# ShapeRegistry root metadata tests


def test_shape_registry_without_root(shape_registry):
    assert shape_registry.get("e_major").root_position is None
    assert shape_registry.get("scale_pattern").root_position is None


def test_shape_registry_with_root(tmp_path):
    path = tmp_path / "rooted.yaml"

    path.write_text(
        """
rooted_shape:
  name: "Rooted Shape"
  root_position: {string_number: 6, fret_offset: 0}
  positions:
    - {string_number: 6, fret_offset: 0}
    - {string_number: 5, fret_offset: 2}
""",
        encoding="utf-8",
    )

    registry = ShapeRegistry(path)
    shape = registry.get("rooted_shape")

    assert shape.root_position == ShapePosition(6, 0)
    assert shape.root_position in shape.positions


def test_shape_registry_invalid_root(tmp_path):
    path = tmp_path / "invalid.yaml"

    path.write_text(
        """
invalid_shape:
  name: "Invalid Shape"
  root_position: {string_number: 5, fret_offset: 2}
  positions:
    - {string_number: 6, fret_offset: 0}
""",
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="Root position must exist within the shape",
    ):
        ShapeRegistry(path)


# Valid anchor fret tests


def test_shape_valid_anchor_frets(e_shape, fretboard):
    assert e_shape.valid_anchor_frets(fretboard) == tuple(range(21))


def test_shape_valid_anchor_frets_negative_offsets(fretboard):
    shape = Shape(
        "Negative Offsets",
        (
            ShapePosition(6, -2),
            ShapePosition(5, 0),
            ShapePosition(4, 2),
        ),
    )

    assert shape.valid_anchor_frets(fretboard) == tuple(range(2, 21))


def test_shape_valid_anchor_frets_empty(fretboard):
    shape = Shape("Empty", ())

    assert shape.valid_anchor_frets(fretboard) == ()


def test_shape_valid_anchor_frets_oversized(fretboard):
    shape = Shape(
        "Oversized",
        (
            ShapePosition(6, 0),
            ShapePosition(5, 23),
        ),
    )

    assert shape.valid_anchor_frets(fretboard) == ()


def test_shape_valid_anchor_frets_invalid_string(fretboard):
    shape = Shape("Invalid", (ShapePosition(7, 0),))

    with pytest.raises(ValueError, match="Invalid string number"):
        shape.valid_anchor_frets(fretboard)


# Root-based placement tests


@pytest.mark.parametrize(
    "root, expected",
    [
        ("E4", (0, 12)),
        ("F4", (1, 13)),
        ("F#4", (2, 14)),
        ("G4", (3, 15)),
        ("G#4", (4, 16)),
        ("A4", (5, 17)),
        ("A#4", (6, 18)),
        ("B4", (7, 19)),
        ("C4", (8, 20)),
        ("C#4", (9,)),
        ("D4", (10,)),
        ("D#4", (11,)),
    ],
)
def test_shape_find_anchor_frets(rooted_shape, fretboard, root, expected):
    assert (
        rooted_shape.find_anchor_frets(
            fretboard,
            Note.from_string(root),
        )
        == expected
    )


def test_shape_find_anchor_frets_without_root(e_shape, fretboard):
    with pytest.raises(ValueError, match="Shape has no root position"):
        e_shape.find_anchor_frets(fretboard, Note("C", 0, 4))


def test_shape_find_anchor_frets_enharmonic(rooted_shape, fretboard):
    sharp = rooted_shape.find_anchor_frets(fretboard, Note("F", 1, 4))
    flat = rooted_shape.find_anchor_frets(fretboard, Note("G", -1, 4))

    assert sharp == flat == (2, 14)


@pytest.mark.parametrize("octave", range(-1, 10))
def test_shape_find_anchor_frets_ignores_octave(rooted_shape, fretboard, octave):
    assert rooted_shape.find_anchor_frets(
        fretboard,
        Note("C", 0, octave),
    ) == (8, 20)


def test_shape_find_anchor_frets_negative_root_offset(fretboard):
    shape = Shape(
        "Negative Root Offset",
        (
            ShapePosition(6, -2),
            ShapePosition(5, 0),
            ShapePosition(4, 2),
        ),
        root_position=ShapePosition(6, -2),
    )

    assert shape.find_anchor_frets(fretboard, Note("E", 0, 4)) == (2, 14)


def test_shape_find_anchor_frets_no_matches(fretboard):
    shape = Shape(
        "Full Neck",
        (
            ShapePosition(6, 0),
            ShapePosition(5, 22),
        ),
        root_position=ShapePosition(6, 0),
    )

    assert shape.valid_anchor_frets(fretboard) == (0,)
    assert shape.find_anchor_frets(fretboard, Note("F", 0, 4)) == ()


def test_shape_find_anchor_frets_alternate_tuning(rooted_shape):
    instrument = get_instrument_registry().get(
        "six_string_22",
        tuning="drop_d",
    )

    fretboard = Fretboard(instrument)

    assert rooted_shape.find_anchor_frets(fretboard, Note("E", 0, 4)) == (2, 14)


# Shape region tests


def test_shape_to_region(e_shape, fretboard):
    region = e_shape.to_region(fretboard, 8)

    assert isinstance(region, FretboardRegion)
    assert region.fretboard is fretboard
    assert region.start_fret == 7
    assert region.end_fret == 11
    assert region.position_count == 30


def test_shape_to_region_without_padding(e_shape, fretboard):
    region = e_shape.to_region(
        fretboard,
        anchor_fret=8,
        padding_before=0,
        padding_after=0,
    )

    assert region.start_fret == 8
    assert region.end_fret == 10
    assert region.position_count == 18


def test_shape_to_region_custom_padding(e_shape, fretboard):
    region = e_shape.to_region(
        fretboard,
        anchor_fret=8,
        padding_before=2,
        padding_after=3,
    )

    assert region.start_fret == 6
    assert region.end_fret == 13
    assert region.position_count == 48


def test_shape_to_region_nut_boundary(e_shape, fretboard):
    region = e_shape.to_region(fretboard, 0)

    assert region.start_fret == 0
    assert region.end_fret == 3


def test_shape_to_region_upper_boundary(e_shape, fretboard):
    region = e_shape.to_region(fretboard, 20)

    assert region.start_fret == 19
    assert region.end_fret == 22


def test_shape_to_region_excessive_padding(e_shape, fretboard):
    region = e_shape.to_region(
        fretboard,
        anchor_fret=8,
        padding_before=100,
        padding_after=100,
    )

    assert region.start_fret == 0
    assert region.end_fret == 22
    assert region.positions == fretboard.positions


@pytest.mark.parametrize(
    "padding_before, padding_after",
    [
        (-1, 0),
        (0, -1),
        (-1, -1),
    ],
)
def test_shape_to_region_invalid_padding(
    e_shape, fretboard, padding_before, padding_after
):
    with pytest.raises(
        ValueError,
        match="Region padding cannot be negative",
    ):
        e_shape.to_region(
            fretboard,
            anchor_fret=8,
            padding_before=padding_before,
            padding_after=padding_after,
        )


def test_shape_to_region_empty(fretboard):
    shape = Shape("Empty", ())

    with pytest.raises(
        ValueError,
        match="Cannot create a region from an empty shape",
    ):
        shape.to_region(fretboard, 0)


@pytest.mark.parametrize("anchor_fret", [-1, 21, 22, 23])
def test_shape_to_region_invalid_anchor(e_shape, fretboard, anchor_fret):
    with pytest.raises(ValueError, match="Invalid fret"):
        e_shape.to_region(fretboard, anchor_fret)


def test_shape_to_region_invalid_string(fretboard):
    shape = Shape(
        "Invalid String",
        (ShapePosition(7, 0),),
    )

    with pytest.raises(ValueError, match="Invalid string number"):
        shape.to_region(fretboard, 0)


def test_shape_to_region_negative_offsets(fretboard):
    shape = Shape(
        "Negative Offsets",
        (
            ShapePosition(6, -2),
            ShapePosition(5, 0),
            ShapePosition(4, 2),
        ),
    )

    region = shape.to_region(fretboard, 5)

    assert region.start_fret == 2
    assert region.end_fret == 8


@pytest.mark.parametrize("anchor_fret", range(21))
def test_shape_to_region_contains_shape(e_shape, fretboard, anchor_fret):
    region = e_shape.to_region(fretboard, anchor_fret)
    positions = e_shape.place(fretboard, anchor_fret)

    assert set(positions) <= set(region.positions)


def test_shape_to_region_scale(e_shape, fretboard):
    scale = Scale(
        Note("C", 0, 4),
        ScaleRegistry().get("major"),
    )

    region = e_shape.to_region(fretboard, 8)
    positions = region.find_scale(scale)

    assert {position.pitch_class for position in positions} == {0, 2, 4, 5, 7, 9, 11}

    assert set(e_shape.place(fretboard, 8)) <= set(positions)


def test_shape_to_region_arpeggio(e_shape, fretboard):
    chord = Chord(
        Note("C", 0, 4),
        ChordRegistry().get("major"),
    )

    region = e_shape.to_region(fretboard, 8)
    positions = region.find_chord(chord)

    assert {position.pitch_class for position in positions} == {0, 4, 7}

    assert set(e_shape.place(fretboard, 8)) < set(positions)


def test_shape_to_region_alternate_tuning(e_shape):
    instrument = get_instrument_registry().get(
        "six_string_22",
        tuning="drop_d",
    )

    fretboard = Fretboard(instrument)
    region = e_shape.to_region(fretboard, 0)

    assert region.start_fret == 0
    assert region.end_fret == 3
    assert region.positions[0] == FretPosition(6, 0, 38)


# Automatic region placement tests


def test_shape_find_regions(rooted_shape, fretboard):
    regions = rooted_shape.find_regions(fretboard, Note("C", 0, 4))

    assert len(regions) == 2
    assert all(isinstance(region, FretboardRegion) for region in regions)

    assert tuple((region.start_fret, region.end_fret) for region in regions) == (
        (7, 11),
        (19, 22),
    )


def test_shape_find_regions_without_padding(rooted_shape, fretboard):
    regions = rooted_shape.find_regions(
        fretboard,
        Note("C", 0, 4),
        padding_before=0,
        padding_after=0,
    )

    assert tuple((region.start_fret, region.end_fret) for region in regions) == (
        (8, 10),
        (20, 22),
    )


def test_shape_find_regions_custom_padding(rooted_shape, fretboard):
    regions = rooted_shape.find_regions(
        fretboard,
        Note("C", 0, 4),
        padding_before=2,
        padding_after=3,
    )

    assert tuple((region.start_fret, region.end_fret) for region in regions) == (
        (6, 13),
        (18, 22),
    )


def test_shape_find_regions_without_root(e_shape, fretboard):
    with pytest.raises(ValueError, match="Shape has no root position"):
        e_shape.find_regions(fretboard, Note("C", 0, 4))


def test_shape_find_regions_no_matches(fretboard):
    shape = Shape(
        "Full Neck",
        (
            ShapePosition(6, 0),
            ShapePosition(5, 22),
        ),
        root_position=ShapePosition(6, 0),
    )

    assert shape.find_regions(fretboard, Note("F", 0, 4)) == ()


@pytest.mark.parametrize(
    "padding_before, padding_after",
    [
        (-1, 0),
        (0, -1),
        (-1, -1),
    ],
)
def test_shape_find_regions_invalid_padding(
    rooted_shape, fretboard, padding_before, padding_after
):
    with pytest.raises(
        ValueError,
        match="Region padding cannot be negative",
    ):
        rooted_shape.find_regions(
            fretboard,
            Note("C", 0, 4),
            padding_before=padding_before,
            padding_after=padding_after,
        )


def test_shape_find_regions_enharmonic(rooted_shape, fretboard):
    sharp = rooted_shape.find_regions(fretboard, Note("F", 1, 4))
    flat = rooted_shape.find_regions(fretboard, Note("G", -1, 4))

    assert tuple(region.positions for region in sharp) == tuple(
        region.positions for region in flat
    )


def test_shape_find_regions_alternate_tuning(rooted_shape):
    instrument = get_instrument_registry().get(
        "six_string_22",
        tuning="drop_d",
    )

    fretboard = Fretboard(instrument)

    regions = rooted_shape.find_regions(fretboard, Note("E", 0, 4))

    assert tuple((region.start_fret, region.end_fret) for region in regions) == (
        (1, 5),
        (13, 17),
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
def test_shape_find_regions_matches_anchors(rooted_shape, fretboard, root):
    note = Note.from_string(root)

    anchors = rooted_shape.find_anchor_frets(fretboard, note)
    regions = rooted_shape.find_regions(fretboard, note)

    assert len(regions) == len(anchors)

    for anchor, region in zip(anchors, regions, strict=True):
        expected = rooted_shape.to_region(fretboard, anchor)

        assert region.positions == expected.positions
        assert set(rooted_shape.place(fretboard, anchor)) <= set(region.positions)
