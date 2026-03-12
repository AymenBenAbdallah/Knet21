import math
from lib.knet21_gen_harmonics import Knet21GenHarmonics, ndarray
from constants import (
    SAMPLE_PATH,
    SAMPLE_RATE,
    CIRCLE_OF_FIFTHS,
    CIRCLE_OF_FOURTHS,
    MOOD_CONFIG,
)
from lib.cof_utils import (
    pitch_class_from_freq,
    pc_to_freq_nearest,
    rotate_circle,
    get_opposites,
    get_neighbors_from_circle,
    PC_NAME,
)
from typing import Optional, List, Union

from random import choice

class Knet21GenCoF(Knet21GenHarmonics):
    """
    Class representing the Circle of Fifths and Fourths.
    """
    def __init__(
            self,
            root_frequency: float,
            sample_rate: int = SAMPLE_RATE,
            sample_path: str = SAMPLE_PATH,
        ) -> None:
        """
        this method initializes the Knet21GenCoF class.

        :param root_frequency: Root frequency in Hertz.

        :param sample_rate: Sample rate in samples per second.

        :param sample_path: Path to the directory where samples are stored.

        :return: None
        """
        super().__init__(sample_rate, sample_path)

        self.root_frequency = root_frequency

        # compute root pitch-class and midi number
        midi_number, self.root_pc = pitch_class_from_freq(root_frequency)
        self.root_midi = midi_number

        # rotated circles (pitch-class order) for neighbor/opposite selection
        self.principal = rotate_circle(CIRCLE_OF_FIFTHS, self.root_pc)
        self.perfect_fourth = rotate_circle(CIRCLE_OF_FOURTHS, self.root_pc)
    
    def generate_harmonic_wave(
            self,
            duration: float,
            frequency: Optional[float] = None,
            harmonic_dict: Optional[dict] = None,
        ) -> ndarray:
        """
        This method generates a harmonic wave based on the root frequency.

        :param duration: Duration of the harmonic wave in seconds.

        :param frequency: Frequency of the harmonic wave in Hertz.

        :param harmonic_dict: Dictionary specifying harmonic levels and their amplitudes.

        :return: Numpy array containing the harmonic wave samples.
        """
        return super().generate_harmonic_wave(
            frequency if frequency is not None else self.root_frequency,
            duration,
            harmonic_dict,
        )
    
    def generate_saw_wave(
        self,
        duration: float,
        frequency: Optional[float] = None,
        depth_level: int = 5,
    ) -> ndarray:
        """
        This method generates a saw wave based on the root frequency.

        :param duration: Duration of the saw wave in seconds.

        :param frequency: Frequency of the saw wave in Hertz.

        :param depth_level: Depth level of the saw wave.

        :return: Numpy array containing the saw wave samples.
        """
        return super().generate_saw_wave(
            frequency if frequency is not None else self.root_frequency,
            duration,
            depth_level,
        )
    
    def generate_square_wave(
        self,
        duration: float,
        frequency: Optional[float] = None,
    ) -> ndarray:
        """
        This method generates a square wave based on the root frequency.

        :param duration: Duration of the square wave in seconds.

        :param frequency: Frequency of the square wave in Hertz.

        :return: Numpy array containing the square wave samples.
        """
        return super().generate_square_wave(
            frequency if frequency is not None else self.root_frequency,
            duration,
        )
    
    def get_compatible_keys(
        self,
        octave: int = 1,
    ) -> tuple:
        """
        This method returns the compatible keys in the Circle of Fifths.

        :param octave: Octave multiplier.

        :return: Tuple containing frequencies of compatible keys.
        """
        """
        Return two compatible frequencies (fifth and fourth relatives) placed
        in the nearest octave relative to `self.root_frequency`.

        `octave` is an integer offset where 0 = no extra octave, 1 = default
        (nearest octave), 2 = one extra octave up, etc.
        """
        # compute pitch-classes for fifth (+7) and fourth (+5)
        fifth_pc = (self.root_pc + 7) % 12
        fourth_pc = (self.root_pc + 5) % 12

        # convert to frequencies nearest the root
        f_fifth = pc_to_freq_nearest(self.root_frequency, self.root_pc, fifth_pc)
        f_fourth = pc_to_freq_nearest(self.root_frequency, self.root_pc, fourth_pc)

        # apply explicit octave offset (integer number of octaves)
        if octave > 1:
            f_fifth *= 2 ** (octave - 1)
            f_fourth *= 2 ** (octave - 1)
        elif octave < 1:
            f_fifth /= 2 ** (1 - octave)
            f_fourth /= 2 ** (1 - octave)

        return (self._normalize_to_nearest_octave(f_fifth), self._normalize_to_nearest_octave(f_fourth))

    def get_tense_keys(
        self,
        octave: int = 1,
    ) -> tuple:
        """
        This method returns the tense keys in the Circle of Fifths.

        :param octave: Octave multiplier.

        :return: Tuple containing frequencies of tense keys.
        """
        """
        Return two 'tense' candidate frequencies taken from the opposite side
        of the rotated circle, then normalized to the octave nearest the root.

        `octave` behaves like in `get_compatible_keys`.
        """
        # get pitch-class opposites from helper
        pc_a, pc_b = get_opposites(CIRCLE_OF_FIFTHS, self.root_pc)

        f_a = pc_to_freq_nearest(self.root_frequency, self.root_pc, pc_a)
        f_b = pc_to_freq_nearest(self.root_frequency, self.root_pc, pc_b)

        # apply explicit octave offset
        if octave > 1:
            f_a *= 2 ** (octave - 1)
            f_b *= 2 ** (octave - 1)
        elif octave < 1:
            f_a /= 2 ** (1 - octave)
            f_b /= 2 ** (1 - octave)

        return (self._normalize_to_nearest_octave(f_a), self._normalize_to_nearest_octave(f_b))

    def _normalize_to_nearest_octave(self, freq: float) -> float:
        """
        Shift ``freq`` by powers of two so its ratio to ``self.root_frequency``
        is within ``[0.5, 2)``. This places the candidate in the octave
        nearest the root, avoiding mismatched octave combinations (for
        example: root A4 paired with E3).

        :param freq: Frequency in Hertz to normalize.

        :return: Frequency adjusted to be within the octave nearest the root.
        """
        if freq <= 0:
            return freq

        ratio = freq / self.root_frequency

        # move ratio into [0.5, 2) by octave shifting
        while ratio >= 2.0:
            ratio /= 2.0
        while ratio < 0.5:
            ratio *= 2.0

        return self.root_frequency * ratio

    def get_tone(
        self,
        moods: Union[str, List[str]] = "bright",
        intensity: float = 0.5,
    ) -> float:
        """
        Get a frequency based on emotional mood(s).

        This is the user-friendly API that doesn't require music theory knowledge.
        Moods can be combined to layer emotional qualities.

        Available moods:
            - "bright": higher, lighter tones
            - "dark": lower, heavier tones
            - "warm": resolving, comforting (fourths direction)
            - "building": rising energy (fifths direction)
            - "tense": dissonant, unstable
            - "anxious": high-pitched tension
            - "ominous": low, heavy tension

        :param moods: Single mood string or list of moods to combine.
                      When combining, later moods override earlier ones for
                      conflicting properties.

        :param intensity: 0.0 to 1.0 - a continuous dial for mood strength.
                          0.0 = no effect (returns root frequency)
                          0.5 = moderate effect
                          1.0 = full effect (one octave shift if applicable)
                          The effect is continuous/smooth, not stepped.

        :return: Frequency in Hz matching the emotional description.
        """
        # Normalize input to list
        if isinstance(moods, str):
            moods = [moods]

        # Start with defaults
        tone_type = "compatible"
        octave_shift = 0  # -1 = down, 0 = same, +1 = up
        direction = "fifth"

        # Apply each mood's configuration (later moods override)
        for mood in moods:
            if mood not in MOOD_CONFIG:
                raise ValueError(f"Unknown mood: '{mood}'. Available: {list(MOOD_CONFIG.keys())}")
            
            config = MOOD_CONFIG[mood]
            
            if "type" in config:
                tone_type = config["type"]
            if "octave_shift" in config:
                octave_shift = config["octave_shift"]
            if "direction" in config:
                direction = config["direction"]

        # Get base frequency from circle of fifths/fourths
        if tone_type == "compatible":
            keys = self.get_compatible_keys(octave=1)  # base octave = 1 (same range)
            # fifth is index 0, fourth is index 1
            base_freq = keys[0] if direction == "fifth" else keys[1]
        elif tone_type == "tense":
            base_freq = self.get_tense_keys(octave=1)[0]
        else:
            base_freq = self.root_frequency

        # CONTINUOUS INTENSITY: blend between root and target
        # intensity=0.0 → pure root (no mood effect)
        # intensity=1.0 → full target (with octave shift applied)
        
        # First, apply octave shift to target based on mood
        target_freq = base_freq
        if octave_shift != 0:
            # Apply octave shift: +1 = double freq, -1 = halve freq
            target_freq = base_freq * (2.0 ** octave_shift)
        
        # Now blend: logarithmic interpolation for perceptually smooth transitions
        # log-interpolation: result = root * (target/root)^intensity
        if intensity <= 0.0:
            return self.root_frequency
        elif intensity >= 1.0:
            return self._normalize_to_nearest_octave(target_freq)
        else:
            # Smooth logarithmic blend
            ratio = target_freq / self.root_frequency
            blended_ratio = ratio ** intensity
            blended_freq = self.root_frequency * blended_ratio
            return self._normalize_to_nearest_octave(blended_freq)

    def get_random_tone(
        self,
        moods: Union[str, List[str]] = "bright",
        intensity: float = 0.5,
    ) -> float:
        """
        Get a random frequency matching the emotional mood(s).

        Same as get_tone() but randomly selects from available options
        (e.g., fifth OR fourth for compatible, either opposite for tense).

        :param moods: Single mood string or list of moods to combine.

        :param intensity: 0.0 to 1.0 - continuous dial for mood strength.
                          0.0 = no effect (returns root)
                          1.0 = full effect

        :return: Random frequency in Hz matching the emotional description.
        """
        # Normalize input to list
        if isinstance(moods, str):
            moods = [moods]

        # Determine type and octave_shift
        tone_type = "compatible"
        octave_shift = 0

        for mood in moods:
            if mood not in MOOD_CONFIG:
                raise ValueError(f"Unknown mood: '{mood}'. Available: {list(MOOD_CONFIG.keys())}")
            config = MOOD_CONFIG[mood]
            if "type" in config:
                tone_type = config["type"]
            if "octave_shift" in config:
                octave_shift = config["octave_shift"]

        # Get candidates (both options)
        if tone_type == "compatible":
            keys = self.get_compatible_keys(octave=1)
        else:
            keys = self.get_tense_keys(octave=1)
        
        # Pick random target
        base_freq = choice(keys)
        
        # Apply octave shift
        target_freq = base_freq * (2.0 ** octave_shift) if octave_shift != 0 else base_freq
        
        # CONTINUOUS INTENSITY: blend between root and target
        if intensity <= 0.0:
            return self.root_frequency
        elif intensity >= 1.0:
            return self._normalize_to_nearest_octave(target_freq)
        else:
            ratio = target_freq / self.root_frequency
            blended_ratio = ratio ** intensity
            blended_freq = self.root_frequency * blended_ratio
            return self._normalize_to_nearest_octave(blended_freq)