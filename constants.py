from os import path

SAMPLE_RATE = 44100
SAMPLE_PATH = path.join(path.dirname(__file__), "samples")
BASE_FREQUENCY_HARMONIC_RATIO = 1.0
OCTAVE_HARMONIC_RATIO = 2
PERFECT_FIFTH_HARMONIC_RATIO = 3/2
PERFECT_FOURTH_HARMONIC_RATIO = 4/3
MAJOR_THIRD_HARMONIC_RATIO = 5/4
MINOR_THIRD_HARMONIC_RATIO = 6/5
FULL_HARMONICS = {
    "base":
        BASE_FREQUENCY_HARMONIC_RATIO,
    "octave":
        OCTAVE_HARMONIC_RATIO,
    "perfect_fifth":
        PERFECT_FIFTH_HARMONIC_RATIO,
    "perfect_fourth":
        PERFECT_FOURTH_HARMONIC_RATIO,
    "major_third":
        MAJOR_THIRD_HARMONIC_RATIO,
    "minor_third":
        MINOR_THIRD_HARMONIC_RATIO,
}
MAJOR_THIRD_HARMONIC = {
    "base":
        BASE_FREQUENCY_HARMONIC_RATIO,
    "major_third":
        MAJOR_THIRD_HARMONIC_RATIO,
    "perfect_fifth":
        PERFECT_FIFTH_HARMONIC_RATIO,
}
MINOR_THIRD_HARMONIC = {
    "base":
        BASE_FREQUENCY_HARMONIC_RATIO,
    "minor_third":
        MINOR_THIRD_HARMONIC_RATIO,
    "perfect_fifth":
        PERFECT_FIFTH_HARMONIC_RATIO,
}

CIRCLE_OF_FIFTHS = (
    0,  # C
    7,  # G
    2,  # D
    9,  # A
    4,  # E
    11, # B
    6,  # F#
    1,  # C#
    8,  # G#
    3,  # D#
    10, # A#
    5,  # F
)

CIRCLE_OF_FOURTHS = tuple(reversed(CIRCLE_OF_FIFTHS))

# Mood configuration for emotion-based API
# type: "compatible" (consonant) or "tense" (dissonant)
# octave_shift: how many octaves to shift at full intensity (-1 = down, 0 = same, +1 = up)
# direction: "fifth" (building energy) or "fourth" (resolving/warm)
MOOD_CONFIG = {
    # Brightness moods (octave-based)
    "bright":   {"type": "compatible", "octave_shift": 1, "direction": "fifth"},
    "dark":     {"type": "compatible", "octave_shift": -1, "direction": "fifth"},
    
    # Direction moods (circle direction)
    "warm":     {"type": "compatible", "octave_shift": 0, "direction": "fourth"},
    "building": {"type": "compatible", "octave_shift": 0, "direction": "fifth"},
    
    # Tension moods
    "tense":    {"type": "tense", "octave_shift": 0},
    "anxious":  {"type": "tense", "octave_shift": 1},
    "ominous":  {"type": "tense", "octave_shift": -1},
}

