from constants import SAMPLE_PATH, SAMPLE_RATE
from numpy import (
    linspace,
    ndarray,
    sin,
    pi,
)
from os import path
from sounddevice import (
    default,
    play,
    wait,
)
from soundfile import (
    write,
)

class Knet21GenSine:
    """
    Class that initializes sound generation functions.
    """
    def __init__(
            self,
            sample_rate: int = SAMPLE_RATE,
            sample_path: str = SAMPLE_PATH,
        ):
        """
        Initialize the Knet21GenSine class.

        :param sample_rate: Sample rate in samples per second.

        :param sample_path: Path to the directory where samples are stored.

        :return: None
        """
        default.samplerate = sample_rate
        self.sample_rate = sample_rate
        self.sample_path = sample_path

    def generate_sine_wave(
            self,
            frequency: float,
            duration: float,
            sample_rate: int = SAMPLE_RATE,
        ) -> ndarray:
        """
        Generate a sine wave given a frequency and duration.

        :param frequency: Frequency of the sine wave in Hertz.

        :param duration: Duration of the sine wave in seconds.

        :param sample_rate: Sample rate in samples per second.

        :return: Numpy array containing the sine wave samples.
        """
        t = linspace(0, duration, int(sample_rate * duration), endpoint=True)
        return sin(2 * pi * frequency * t)
    
    def play(self, sample) -> None:
        """
        Play the given audio sample.

        :param sample: Numpy array containing audio samples.
        """
        play(sample)
        wait()
    
    def save(
        self,
        file_name: str,
        sample: ndarray,
    ) -> None:
        """
        Save the given audio sample to a WAV file.

        :param file_name: Name of the file to save the WAV file.

        :param sample_rate: Sample rate in samples per second.
        """
        file_path = path.join(self.sample_path, file_name)
        if not path.exists(file_path):
            write(file_path, sample, self.sample_rate)
        else:
            new_file_name = input(f"file {file_name} already exists. do you want to continue? type yes or else enter new file name (with .wav extension): ")
            if new_file_name.lower() == "yes":
                write(file_path, sample, self.sample_rate)
            else:
                new_file_path = path.join(self.sample_path, new_file_name)
                write(new_file_path, sample, self.sample_rate)