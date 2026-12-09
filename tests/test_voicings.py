import pytest

from chord_compass.instrument.fretted.fretboard import Fretboard, FretPosition
from chord_compass.instrument.fretted.guitar import get_instrument_registry
from chord_compass.instrument.fretted.voicings import Voicing


@pytest.fixture
def fretboard():
    instrument = get_instrument_registry().get("six_string_22")
    return Fretboard(instrument)


@pytest.fixture
def c_major(fretboard):
    return Voicing(
        (
            fretboard.position_at(5, 3),
            fretboard.position_at(4, 2),
            fretboard.position_at(3, 0),
            fretboard.position_at(2, 1),
            fretboard.position_at(1, 0),
        )
    )


def test_voicing_positions(c_major):
    assert c_major.positions == (
        FretPosition(5, 3, 48),
        FretPosition(4, 2, 52),
        FretPosition(3, 0, 55),
        FretPosition(2, 1, 60),
        FretPosition(1, 0, 64),
    )


def test_voicing_note_count(c_major):
    assert c_major.note_count == 5


def test_voicing_midi_numbers(c_major):
    assert c_major.midi_numbers == (48, 52, 55, 60, 64)


def test_voicing_pitch_classes(c_major):
    assert c_major.pitch_classes == (0, 4, 7, 0, 4)


def test_voicing_unique_pitch_classes(c_major):
    assert c_major.unique_pitch_classes == frozenset({0, 4, 7})


def test_voicing_bass(c_major):
    assert c_major.bass == FretPosition(5, 3, 48)


def test_voicing_soprano(c_major):
    assert c_major.soprano == FretPosition(1, 0, 64)


def test_voicing_string_order(c_major):
    voicing = Voicing(tuple(reversed(c_major.positions)))

    assert voicing.positions == c_major.positions


def test_voicing_duplicate_string(fretboard):
    with pytest.raises(
        ValueError,
        match="Multiple positions on the same string",
    ):
        Voicing(
            (
                fretboard.position_at(6, 0),
                fretboard.position_at(6, 3),
            )
        )


def test_voicing_duplicate_position(fretboard):
    position = fretboard.position_at(6, 0)

    with pytest.raises(
        ValueError,
        match="Multiple positions on the same string",
    ):
        Voicing((position, position))


def test_voicing_duplicate_pitches(fretboard):
    voicing = Voicing(
        (
            fretboard.position_at(6, 5),
            fretboard.position_at(5, 0),
        )
    )

    assert voicing.note_count == 2
    assert voicing.midi_numbers == (45, 45)
    assert voicing.pitch_classes == (9, 9)
    assert voicing.unique_pitch_classes == frozenset({9})


def test_voicing_empty():
    voicing = Voicing(())

    assert voicing.positions == ()
    assert voicing.note_count == 0
    assert voicing.midi_numbers == ()
    assert voicing.pitch_classes == ()
    assert voicing.unique_pitch_classes == frozenset()
    assert voicing.bass is None
    assert voicing.soprano is None


def test_voicing_single_note(fretboard):
    position = fretboard.position_at(6, 0)
    voicing = Voicing((position,))

    assert voicing.note_count == 1
    assert voicing.bass == position
    assert voicing.soprano == position


def test_voicing_muted_strings(fretboard):
    voicing = Voicing(
        (
            fretboard.position_at(6, 0),
            fretboard.position_at(3, 0),
            fretboard.position_at(1, 0),
        )
    )

    assert voicing.note_count == 3
    assert tuple(position.string_number for position in voicing.positions) == (6, 3, 1)


def test_voicing_reentrant_tuning():
    # Open strings of a standard high-G ukulele.
    voicing = Voicing(
        (
            FretPosition(4, 0, 67),
            FretPosition(3, 0, 60),
            FretPosition(2, 0, 64),
            FretPosition(1, 0, 69),
        )
    )

    assert voicing.midi_numbers == (67, 60, 64, 69)
    assert voicing.bass == FretPosition(3, 0, 60)
    assert voicing.soprano == FretPosition(1, 0, 69)


def test_voicing_crossed_pitches(fretboard):
    voicing = Voicing(
        (
            fretboard.position_at(6, 22),
            fretboard.position_at(5, 0),
        )
    )

    assert voicing.midi_numbers == (62, 45)
    assert voicing.bass == FretPosition(5, 0, 45)
    assert voicing.soprano == FretPosition(6, 22, 62)
