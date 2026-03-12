# Changelog

All notable changes to Knet21 will be documented in this file.

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] - 2026-03-12

### Added
- **Sine wave generator** (`Knet21GenSine`) — generate, play, and save WAV files
- **Harmonic wave generator** (`Knet21GenHarmonics`) — additive synthesis with configurable harmonic dictionaries
- **Saw wave** from harmonic series with depth control
- **Square wave** from odd harmonics with depth control
- **Bulk append** for sequencing multiple audio samples
- **Circle of Fifths engine** (`Knet21GenCoF`) — harmonic relationship backbone
- **Mood-based API** with 7 moods: bright, dark, warm, building, tense, anxious, ominous
- **Continuous intensity** (0.0–1.0) with logarithmic interpolation
- **Combined moods** — layer multiple emotions in a single tone request
- **Random tone selection** (`get_random_tone`) for creative variation
- **Compatible/tense key detection** with octave normalization
- **Pitch-class utilities** (`cof_utils.py`) — frequency↔pitch-class conversion, circle rotation, neighbor/opposite selection
- **Session logger** — full JSON logging of all parameters for reproducibility
- **Intensity sweep demo** in `main.py`
- **GPL-3.0 license**

### Internal
- Harmonic ratios as constants (octave, fifth, fourth, major/minor third)
- Mood configuration dictionary for extensible mood definitions
- Octave-aware frequency normalization
