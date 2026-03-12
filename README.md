# Knet21

**Emotion-driven music composition engine.** Create original electronic music by describing how you want it to *feel*, not by knowing music theory.

Instead of thinking in notes, scales, and chord progressions, Knet21 lets you compose with emotions:

```python
from constants import SAMPLE_RATE, SAMPLE_PATH
from lib.knet21_gen_cof import Knet21GenCoF

gen = Knet21GenCoF(root_frequency=440.0, sample_rate=SAMPLE_RATE, sample_path=SAMPLE_PATH)

# Get a frequency that feels "dark"
freq = gen.get_tone(moods="dark", intensity=0.7)

# Combine moods
freq = gen.get_tone(moods=["bright", "tense"], intensity=0.5)

# Generate audio and play it
wave = gen.generate_harmonic_wave(duration=2.0, frequency=freq)
gen.play(wave)
```

## How It Works

Knet21 uses the **Circle of Fifths** as its harmonic backbone, but hides all theory behind an emotion-based API:

- **Compatible tones** (neighbors on the circle) → smooth, consonant
- **Tense tones** (opposites on the circle) → dissonant, unstable
- **Fifths direction** → building energy, anticipation
- **Fourths direction** → resolution, warmth

Intensity is a continuous dial (0.0–1.0) that blends logarithmically between root and target, giving you smooth tonal transitions.

## Available Moods

| Mood | Effect | Direction |
|------|--------|-----------|
| `bright` | Higher, lighter tones | Fifths, octave up |
| `dark` | Lower, heavier tones | Fifths, octave down |
| `warm` | Resolving, comforting | Fourths |
| `building` | Rising energy | Fifths |
| `tense` | Dissonant, unstable | Opposite side of circle |
| `anxious` | High-pitched tension | Opposite, octave up |
| `ominous` | Low, heavy tension | Opposite, octave down |

Moods can be combined: `["dark", "tense"]` layers their properties.

## Features

- **Sine, harmonic, saw, and square wave generation** from scratch using additive synthesis
- **Mood-based tone selection** via Circle of Fifths/Fourths
- **Continuous intensity blending** with logarithmic interpolation
- **Session logging** for full reproducibility — every parameter is recorded in JSON
- **WAV export** for all generated audio

## Installation

```bash
git clone https://github.com/AymenBenAbdallah/knet21.git
cd knet21
pip install -r requirements.txt
```

### Requirements

- Python 3.10+
- NumPy
- SoundDevice (for playback)
- SoundFile (for WAV export)

## Quick Start

```bash
# Run the demo (intensity sweep across all moods)
python main.py
```

This plays a sweep of all 7 moods at 5 intensity levels — 35 tones total — so you can hear the full emotional palette.

## Project Structure

```
knet21/
├── constants.py              # Harmonic ratios, circle definitions, mood config
├── main.py                   # Demo scripts
├── lib/
│   ├── knet21_gen_sine.py    # Base: sine wave generation, playback, saving
│   ├── knet21_gen_harmonics.py  # Harmonic series, saw wave, square wave
│   ├── knet21_gen_cof.py     # Circle of Fifths, mood API, constraint engine
│   ├── cof_utils.py          # Pitch-class math, circle rotation helpers
│   └── session_logger.py     # JSON session logging for reproducibility
├── sessions/                 # Saved session logs (JSON)
└── samples/                  # Generated audio (gitignored)
```

## Session Logging

Every tone choice, wave generation, and operation is logged:

```python
from lib.session_logger import SessionLogger

logger = SessionLogger(session_name="my_session")
logger.log_tone(moods="dark", intensity=0.7, result_frequency=329.63)
logger.save()  # → sessions/my_session.json
```

Reload a session to reproduce the exact same sounds.

## Roadmap

- [x] Sine wave generation
- [x] Harmonic series synthesis
- [x] Chord generation from frequency ratios
- [x] Saw & square waves (additive synthesis)
- [x] Emotion mapping via Circle of Fifths
- [x] Mood-based API with continuous intensity
- [x] Session logging for reproducibility
- [ ] Constraint engine ("what fits next?")
- [ ] Loop/rhythm system
- [ ] Generative composition from emotional input
- [ ] Mixing and mastering pipeline

## License

This project is licensed under the **GNU General Public License v3.0** — see the [LICENSE](LICENSE) file for details.

If you use or build upon this code, your work must also be open-source under GPL-3.0.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.
