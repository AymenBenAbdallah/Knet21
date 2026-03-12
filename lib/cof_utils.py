"""
Helper utilities for Circle-of-Fifths pitch-class operations.

Provides conversion between frequency and pitch-class, nearest-octave
frequency placement, circle rotation, and neighbor/opposite selection.
"""
from typing import Iterable, List, Tuple
import math

# Pitch-class name map for convenience/debugging
PC_NAME = {
    0: "C",
    1: "C#",
    2: "D",
    3: "D#",
    4: "E",
    5: "F",
    6: "F#",
    7: "G",
    8: "G#",
    9: "A",
    10: "A#",
    11: "B",
}


def pitch_class_from_freq(freq: float) -> Tuple[int, int]:
    """
    Compute MIDI note number and pitch-class from a frequency.

    :param freq: Frequency in Hertz.

    :return: Tuple containing (midi_number, pitch_class) where
             ``pitch_class`` is in range 0..11.
    """
    midi = int(round(12 * math.log2(freq / 440.0) + 69))
    return midi, midi % 12


def pc_to_freq_nearest(root_freq: float, root_pc: int, target_pc: int) -> float:
    """
    Convert a target pitch-class to a frequency placed in the octave
    nearest the given root frequency.

    :param root_freq: Reference/root frequency in Hertz.

    :param root_pc: Root pitch-class (0..11).

    :param target_pc: Target pitch-class to convert (0..11).

    :return: Frequency in Hertz for the target pitch-class placed in the
             octave that is closest to ``root_freq``.
    """
    semitone_diff = (int(target_pc) - int(root_pc))
    f = root_freq * (2 ** (semitone_diff / 12.0))

    # shift octave up while it gets closer
    while abs(f * 2 - root_freq) < abs(f - root_freq):
        f *= 2
    # shift octave down while it gets closer
    while abs(f / 2 - root_freq) < abs(f - root_freq):
        f /= 2

    return f


def rotate_circle(circle: Iterable[int], root_pc: int) -> List[int]:
    """
    Rotate the given pitch-class circle so that the element after the
    ``root_pc`` becomes the first element in the rotated list.

    :param circle: Iterable of pitch-classes (0..11) ordered by fifths.

    :param root_pc: Root pitch-class used to rotate the circle.

    :return: A list containing the rotated pitch-classes where the root
             itself is placed at the end of the list.
    """
    circle = list(circle)
    if root_pc in circle:
        idx = circle.index(root_pc)
    else:
        # fallback to nearest pitch-class if exact not found
        idx = min(range(len(circle)), key=lambda i: abs(circle[i] - root_pc))
    return circle[idx + 1 :] + circle[: idx + 1]


def circular_distance(i: int, j: int, n: int = 12) -> int:
    """
    Compute minimal distance on a modulus-``n`` circle between indices
    ``i`` and ``j``.

    :param i: First index.

    :param j: Second index.

    :param n: Modulus (defaults to 12 for pitch-classes).

    :return: Minimal circular distance (integer).
    """
    a = (i - j) % n
    b = (j - i) % n
    return min(a, b)


def get_neighbors_from_circle(circle: Iterable[int], root_pc: int, depth: int = 1) -> List[int]:
    """
    Return neighbor pitch-classes from the rotated circle.

    :param circle: Iterable of pitch-classes in fifths order.

    :param root_pc: Root pitch-class for rotation.

    :param depth: Number of neighbors to return on each side.

    :return: List of neighbor pitch-classes (clockwise then counter-clockwise).
    """
    rotated = rotate_circle(circle, root_pc)
    neighbors = []
    for i in range(depth):
        if i < len(rotated):
            neighbors.append(rotated[i])
    for i in range(1, depth + 1):
        if len(rotated) - i >= 0:
            neighbors.append(rotated[-i])
    return neighbors


def get_opposites(circle: Iterable[int], root_pc: int) -> Tuple[int, int]:
    """
    Return the two pitch-classes on the opposite side of the circle.

    :param circle: Iterable of pitch-classes in fifths order.

    :param root_pc: Root pitch-class used to rotate the circle.

    :return: Tuple containing the two central pitch-classes opposite the root.
    """
    rotated = rotate_circle(circle, root_pc)
    mid = len(rotated) // 2
    a = rotated[mid - 1]
    b = rotated[mid]
    return a, b
