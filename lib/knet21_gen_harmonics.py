from lib.knet21_gen_sine import Knet21GenSine
from constants import (
    SAMPLE_PATH,
    SAMPLE_RATE,
)
from numpy import (
    abs as np_abs,
    concatenate as np_concatenate,
    max as np_max,
    ndarray,
    pi as np_pi,
    sum as np_sum,
)
from typing import Optional

class Knet21GenHarmonics(Knet21GenSine):
    """
    Class that generates harmonic waves.
    """
    def __init__(
            self,
            sample_rate: int = SAMPLE_RATE,
            sample_path: str = SAMPLE_PATH,
        ) -> None:
        """
        Initialize the Knet21GenHarmonics class.

        :param sample_rate: Sample rate in samples per second.

        :param sample_path: Path to the directory where samples are stored.

        :return: None
        """
        super().__init__(sample_rate, sample_path)
    
    def generate_harmonic_wave(
            self,
            base_frequency: float,
            duration: float,
            harmonic_dict: Optional[dict] = None,
    ) -> ndarray:
        """
        Generate a harmonic wave given a base frequency and duration.

        :param base_frequency: Base frequency of the harmonic wave in Hertz.

        :param duration: Duration of the harmonic wave in seconds.

        :param harmonic_dict: Dictionary specifying harmonic levels and their amplitudes.

        :return: Numpy array containing the harmonic wave samples.
        """
        if harmonic_dict is None:
            harmonic_dict = {"base": 1.0}
        samples = [
                self.generate_sine_wave(multiplier * base_frequency, duration, self.sample_rate) for multiplier in harmonic_dict.values()
        ]
        sample = np_sum(
            samples,
            axis=0,
        )
        sample = sample / np_max(np_abs(sample))
        return sample
    
    def generate_saw_wave(
        self,
        frequency: float,
        duration: float,
        depth_level: int = 5,
    ) -> ndarray:
        """
        Generate a saw wave given a frequency and duration.

        :param frequency: Frequency of the saw wave in Hertz.

        :param duration: Duration of the saw wave in seconds.

        :param depth_level: Number of harmonic levels to include in the saw wave.

        :return: Numpy array containing the saw wave samples.
        """
        samples = [
                (-1)**n*(1/n)*self.generate_sine_wave(n*frequency, duration, self.sample_rate) for n in range(1, depth_level + 1)
        ]
        sample = (-2) * np_sum(
            samples,
            axis=0,
        ) / np_pi
        sample = sample / np_max(np_abs(sample))
        return sample
    
    def generate_square_wave(
        self,
        frequency: float,
        duration: float,
        depth_level: int = 5,
    ) -> ndarray:
        """
        Generate a square wave given a frequency and duration.

        :param frequency: Frequency of the square wave in Hertz.

        :param duration: Duration of the square wave in seconds.

        :param depth_level: Number of harmonic levels to include in the square wave.

        :return: Numpy array containing the square wave samples.
        """
        samples = [
                self.generate_sine_wave((2*n + 1)*frequency, duration, self.sample_rate) / (2*n + 1) for n in range(depth_level)
        ]
        sample = 4 * np_sum(
            samples,
            axis=0,
        ) / np_pi
        sample = sample / np_max(np_abs(sample))
        return sample
    
    def append_bulk(
        self,
        samples_list: list,
    ) -> ndarray:
        """
        This method appends multiple audio samples into a single sample.

        :param samples_list: List of numpy arrays containing audio samples.

        :return: Numpy array containing the appended audio samples.
        """
        return np_concatenate(samples_list)