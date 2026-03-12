# Contributing to Knet21

Thanks for your interest in contributing! Knet21 is an open-source project and welcomes contributions from the community.

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/AymenBenAbdallah/knet21.git
   cd knet21
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a branch for your work:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Code Style

- Use clear, descriptive variable and function names
- Type hints on all function signatures
- Keep functions focused — one function, one job

## Docstrings (Sphinx-compatible)

All public classes and methods **must** have docstrings following the Sphinx `reST` format. This ensures we can auto-generate documentation in the future.

### Format

```python
def generate_harmonic_wave(
    self,
    base_frequency: float,
    duration: float,
    harmonic_dict: Optional[dict] = None,
) -> ndarray:
    """
    This method generates a harmonic wave given a base frequency and duration.

    :param base_frequency: Base frequency of the harmonic wave in Hertz.

    :param duration: Duration of the harmonic wave in seconds.

    :param harmonic_dict: Dictionary specifying harmonic levels and their amplitudes.

    :return: Numpy array containing the harmonic wave samples.
    """
```

### Rules

1. **First line:** Start with `This method` + **present-tense verb** (e.g., generates, calculates, returns, plays, saves). Do **not** use `will`, `should`, or `must`.
2. **Blank line** after the summary before parameters.
3. **`:param name:`** for each parameter — one per line, with a blank line between each.
4. **`:return:`** at the end describing what is returned and its type.
5. **`:raises ExceptionType:`** if the method raises exceptions intentionally.
6. **Blank line** between every `:param:`, `:return:`, and `:raises:` entry for readability.
7. **Class docstrings** follow the same pattern but describe the class purpose in one sentence. Constructor parameters go in `__init__`'s docstring, not the class docstring.
8. Keep descriptions **concise but precise** — state units (Hz, seconds, samples) where applicable.

## Architecture

The codebase follows an inheritance chain:

```
Knet21GenSine → Knet21GenHarmonics → Knet21GenCoF
```

Each layer adds capabilities. If you're adding a feature:
- **New wave type?** → Add to `Knet21GenHarmonics`
- **New mood or constraint?** → Add to `Knet21GenCoF` + update `MOOD_CONFIG` in `constants.py`
- **New utility function?** → Consider `cof_utils.py` or a new module in `lib/`

## Submitting Changes

1. Make sure your code runs: `python main.py` should work without errors
2. Test any new features manually (automated tests are planned)
3. Commit with clear messages:
   ```
   Add emotional distance scoring to constraint engine
   ```
   Not:
   ```
   update stuff
   ```
4. Push to your fork and open a Pull Request
5. Describe what your PR does and why

## Reporting Issues

Open an issue with:
- What you expected to happen
- What actually happened
- Steps to reproduce
- Your Python version and OS

## Philosophy

Knet21's core idea is **emotion over theory**. When contributing:
- Prefer intuitive parameter names over music jargon
- Hide complexity behind simple APIs
- If a user needs to know what a "diminished seventh" is to use your feature, rethink the interface

## License

By contributing, you agree that your contributions will be licensed under GPL-3.0.
