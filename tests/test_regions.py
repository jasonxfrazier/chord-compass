import pytest

from chord_compass.instrument.fretted.fretboard import Fretboard, FretPosition
from chord_compass.instrument.fretted.guitar import get_instrument_registry
from chord_compass.instrument.fretted.regions import FretboardRegion
from chord_compass.theory.chords import Chord, ChordRegistry
from chord_compass.theory.notes import Note
from chord_compass.theory.scales import Scale, ScaleRegistry


@pytest.fixture
def fretboard():
    instrument = get_instrument_registry().get("six_string_22")
    return Fretboard(instrument)


@pytest.fixture
def region(fretboard):
    return FretboardRegion(fretboard, 5, 9)


@pytest.fixture
def c_major_scale():
    return Scale(
        Note("C", 0, 4),
        ScaleRegistry().get("major"),
    )


@pytest.fixture
def c_major_chord():
    return Chord(
        Note("C", 0, 4),
        ChordRegistry().get("major"),
    )


# Region geometry tests


def test_region_boundaries(region):
    assert region.start_fret == 5
    assert region.end_fret == 9


def test_region_frets(region):
    assert tuple(region.frets) == (5, 6, 7, 8, 9)


def test_region_fret_count(region):
    assert region.fret_count == 5


def test_region_position_count(region):
    assert region.position_count == 30
    assert len(region.positions) == 30


def test_region_fretboard(region, fretboard):
    assert region.fretboard is fretboard


def test_region_positions(region, fretboard):
    expected = tuple(
        position for position in fretboard.positions if 5 <= position.fret <= 9
    )

    assert region.positions == expected


def test_region_position_order(region):
    assert region.positions[0] == FretPosition(6, 5, 45)
    assert region.positions[-1] == FretPosition(1, 9, 73)


def test_region_all_strings(region):
    assert {position.string_number for position in region.positions} == {
        1,
        2,
        3,
        4,
        5,
        6,
    }


# Region boundary tests


@pytest.mark.parametrize(
    "start, end",
    [
        (-1, 5),
        (0, 23),
        (9, 5),
        (-5, -1),
        (23, 25),
    ],
)
def test_region_invalid_boundaries(fretboard, start, end):
    with pytest.raises(ValueError, match="Invalid fretboard region"):
        FretboardRegion(fretboard, start, end)


@pytest.mark.parametrize("fret", [0, 5, 12, 22])
def test_region_single_fret(fretboard, fret):
    region = FretboardRegion(fretboard, fret, fret)

    assert region.fret_count == 1
    assert region.position_count == 6
    assert all(position.fret == fret for position in region.positions)


def test_region_entire_fretboard(fretboard):
    region = FretboardRegion(fretboard, 0, 22)

    assert region.fret_count == 23
    assert region.position_count == 138
    assert region.positions == fretboard.positions


def test_region_open_strings(fretboard):
    region = FretboardRegion(fretboard, 0, 0)

    assert tuple(position.midi_number for position in region.positions) == (
        40,
        45,
        50,
        55,
        59,
        64,
    )


# Pitch class search tests


def test_region_find_single_pitch_class(region):
    positions = region.find_pitch_classes((0,))

    assert positions == (
        FretPosition(6, 8, 48),
        FretPosition(3, 5, 60),
        FretPosition(1, 8, 72),
    )


def test_region_find_multiple_pitch_classes(region):
    targets = {0, 4, 7}
    positions = region.find_pitch_classes(targets)

    assert positions
    assert {position.pitch_class for position in positions} == targets


def test_region_find_empty_pitch_classes(region):
    assert region.find_pitch_classes(()) == ()


def test_region_find_all_pitch_classes(region):
    assert region.find_pitch_classes(range(12)) == region.positions


def test_region_find_duplicate_pitch_classes(region):
    assert region.find_pitch_classes((0, 0, 4, 4)) == region.find_pitch_classes((0, 4))


def test_region_find_pitch_classes_generator(region):
    targets = (pitch_class for pitch_class in (0, 4, 7))

    assert region.find_pitch_classes(targets) == region.find_pitch_classes((0, 4, 7))


def test_region_find_no_matches(fretboard):
    region = FretboardRegion(fretboard, 0, 0)

    assert region.find_pitch_classes((0,)) == ()


# Scale tests


def test_region_find_scale(region, c_major_scale):
    positions = region.find_scale(c_major_scale)

    assert positions
    assert {position.pitch_class for position in positions} == {0, 2, 4, 5, 7, 9, 11}


def test_region_find_scale_matches_fretboard(region, fretboard, c_major_scale):
    expected = tuple(
        position
        for position in fretboard.find_scale(c_major_scale)
        if region.start_fret <= position.fret <= region.end_fret
    )

    assert region.find_scale(c_major_scale) == expected


# Chord tests


def test_region_find_chord(region, c_major_chord):
    positions = region.find_chord(c_major_chord)

    assert positions
    assert {position.pitch_class for position in positions} == {0, 4, 7}


def test_region_find_chord_matches_fretboard(region, fretboard, c_major_chord):
    expected = tuple(
        position
        for position in fretboard.find_chord(c_major_chord)
        if region.start_fret <= position.fret <= region.end_fret
    )

    assert region.find_chord(c_major_chord) == expected


def test_region_arpeggio_subset_of_scale(region, c_major_scale, c_major_chord):
    scale_positions = set(region.find_scale(c_major_scale))
    chord_positions = set(region.find_chord(c_major_chord))

    assert chord_positions < scale_positions


# Instrument compatibility tests


def test_region_alternate_tuning():
    instrument = get_instrument_registry().get(
        "six_string_22",
        tuning="drop_d",
    )

    region = FretboardRegion(Fretboard(instrument), 0, 5)

    assert region.position_count == 36
    assert region.positions[0] == FretPosition(6, 0, 38)


@pytest.mark.parametrize(
    "instrument_key, string_count",
    [
        ("six_string_22", 6),
        ("seven_string_24", 7),
        ("eight_string_24", 8),
        ("nine_string_24", 9),
    ],
)
def test_region_instrument_string_counts(instrument_key, string_count):
    instrument = get_instrument_registry().get(instrument_key)
    region = FretboardRegion(Fretboard(instrument), 5, 9)

    assert region.position_count == string_count * 5
    assert len(region.positions) == string_count * 5
