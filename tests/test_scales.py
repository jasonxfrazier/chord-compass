import pytest

from chord_compass.theory.intervals import Interval
from chord_compass.theory.scales import ScaleFormula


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
