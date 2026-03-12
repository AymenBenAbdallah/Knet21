"""
Intuitive loop generator helpers.

This module provides a high-level, non-music-theory-centric API for
creating 4-bar and 8-bar loops. Users express loop length as `bars`
(4 or 8), `bpm` (pace) and a human-friendly `density` preset
("sparse", "medium", "dense"). Events are placed on a normalized
timeline (0.0 - 1.0) so callers don't need to think in semiquavers
or quarters.

Key concepts exposed to the user:
- `bars`: 4 or 8 (loop length in measures)
- `bpm`: tempo in beats-per-minute (simple slider for pace)
- `density`: how busy the loop sounds (sparse/medium/dense)
- `swing`: humanizing timing (0.0 none → 0.5 noticeable swing)
- `seed`: reproducible random placement

The implementation places a small number of events across the loop
and overlays generated notes (via the provided `gen`) into a single
audio buffer, returning a NumPy array ready for playback or saving.
"""
from typing import Optional, Sequence, Union
import numpy as np


class LoopGenerator:
    """Create intuitive musical loops without exposing musical note math.

    Users request loops by `bars` (4 or 8), `bpm`, and a `density` preset.

    The generator overlays short events produced with the provided
    `gen` (an instance of your `Knet21GenCoF` generator) and returns
    the combined waveform.
    """

    DENSITY_MAP = {
        "sparse": 6,   # ~6 events per 4-bar loop (approx)
        "medium": 14,  # ~14 events per 4-bar loop
        "dense": 28,   # ~28 events per 4-bar loop
    }

    def __init__(self, gen, bpm: float = 100.0, bars: int = 4, swing: float = 0.0, seed: Optional[int] = None):
        self.gen = gen
        self.bpm = float(bpm)
        self.bars = int(bars)
        self.swing = float(max(0.0, min(0.5, swing)))
        self.sample_rate = getattr(gen, "sample_rate", 44100)
        self.rng = np.random.default_rng(seed)

    def loop_duration(self) -> float:
        """Return loop length in seconds.

        Internal: 1 bar == 4 beats. This detail is hidden from users —
        they simply choose `bars` and `bpm`.
        """
        beats_per_bar = 4
        return (60.0 / self.bpm) * beats_per_bar * self.bars

    def _choose_event_positions(self, density: str) -> np.ndarray:
        """Return event positions as seconds offsets inside the loop.

        Positions are normalized and then converted to seconds. Swing
        introduces asymmetric micro-timing.
        """
        duration = self.loop_duration()

        # base event count scaled from 4-bar baseline
        base_for_4 = self.DENSITY_MAP.get(density, self.DENSITY_MAP["medium"])
        event_count = int(base_for_4 * (self.bars / 4.0))

        # Spread events across the loop
        positions = self.rng.random(event_count)  # 0..1

        # Add small clustered behavior: jitter + optional swing
        jitter = (self.rng.random(event_count) - 0.5) * 0.05  # +/- 5% of loop
        positions = positions + jitter

        if self.swing > 0:
            # apply a subtle swing bias to every other event
            positions[::2] += self.swing * 0.02

        positions = np.clip(positions, 0.0, 0.9999)
        return positions * duration

    def build_loop(self,
                   mood: Union[str, Sequence[str]],
                   intensity: float = 0.5,
                   density: str = "medium",
                   humanize_pitch: float = 0.0,
                   event_duration_fraction: float = 0.18) -> np.ndarray:
        """Construct a loop waveform.

        :param mood: mood name or list-of-moods to feed into `gen.get_tone()`.
        :param intensity: 0.0..1.0 emotional intensity for pitch choices.
        :param density: one of 'sparse', 'medium', 'dense'.
        :param humanize_pitch: max pitch jitter in semitones (+/-).
        :param event_duration_fraction: fraction of loop duration each event lasts.
        :return: numpy array waveform (float32, -1..1)
        """
        total_dur = self.loop_duration()
        total_samples = int(np.ceil(total_dur * self.sample_rate))
        out = np.zeros(total_samples, dtype=np.float32)

        # Candidate base freq (single tonal anchor for the loop)
        base_freq = self.gen.get_tone(moods=mood, intensity=intensity)

        positions = self._choose_event_positions(density)

        # Event duration in seconds
        event_dur = max(0.02, total_dur * float(event_duration_fraction))

        for pos in positions:
            # small random pitch offset for human feel
            freq = float(base_freq)
            if humanize_pitch and self.rng.random() < 0.8:
                cents = (self.rng.random() * 2 - 1) * humanize_pitch
                freq *= 2 ** (cents / 12.0)

            # Generate a short note and add into buffer at offset
            note = self.gen.generate_harmonic_wave(duration=event_dur, frequency=freq)
            start_sample = int(np.floor(pos * self.sample_rate))
            end_sample = start_sample + len(note)
            if end_sample > total_samples:
                # trim note if it overruns
                note = note[: total_samples - start_sample]
                end_sample = total_samples

            out[start_sample:end_sample] += note.astype(np.float32)

        # Normalize to avoid clipping
        peak = np.max(np.abs(out))
        if peak > 0:
            out = out / peak * 0.95

        return out
