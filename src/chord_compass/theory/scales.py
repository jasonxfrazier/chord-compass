from itertools import pairwise

from .intervals import Interval


class ScaleFormula:
    def __init__(
        self,
        name: str,
        intervals: tuple[Interval, ...],
        aliases: tuple[str, ...] = (),
    ):
        self.name = name
        self.intervals = intervals
        self.aliases = aliases

    @property
    def degree_count(self) -> int:
        return len(self.intervals)

    @property
    def semitones(self) -> tuple[int, ...]:
        return tuple(interval.semitones for interval in self.intervals)

    @property
    def steps(self) -> tuple[int, ...]:
        semitones = (*self.semitones, 12)
        return tuple(end - start for start, end in pairwise(semitones))
