from .intervals import DIATONIC_INDICES, Interval
from .notes import NATURAL_PITCH_CLASSES, Note


def transpose(note: Note, interval: Interval) -> Note:
    target_midi = note.midi_number + interval.semitones

    diatonic_position = note.octave * 7 + DIATONIC_INDICES[note.letter]

    target_position = diatonic_position + interval.diatonic_steps

    octave, letter_index = divmod(target_position, 7)
    letter = tuple(DIATONIC_INDICES)[letter_index]

    natural_midi = 12 * (octave + 1) + NATURAL_PITCH_CLASSES[letter]

    accidental = target_midi - natural_midi

    if accidental not in (-1, 0, 1):
        raise ValueError("Unsupported accidental")

    return Note(letter, accidental, octave)
