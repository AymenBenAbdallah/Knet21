"""
Knet21 - Emotion-based music composition demo

This demonstrates the new mood-based API with full session logging
for reproducibility.
"""
from constants import (
    SAMPLE_PATH,
    SAMPLE_RATE,
)
from lib.knet21_gen_cof import Knet21GenCoF
from lib.session_logger import SessionLogger


def demo_mood_api():
    """
    Demonstrate the emotion-based API with logging.
    """
    # Initialize
    root_freq = 440.0  # A4
    duration = 2.0
    
    # Create generator and logger
    gen = Knet21GenCoF(
        root_frequency=root_freq,
        sample_rate=SAMPLE_RATE,
        sample_path=SAMPLE_PATH,
    )
    
    logger = SessionLogger(session_name="mood_demo")
    logger.set_metadata(
        sample_rate=SAMPLE_RATE,
        root_frequency=root_freq,
        description="Demo of emotion-based API",
    )
    
    print("=== Knet21 Mood API Demo ===\n")
    print(f"Root: {root_freq} Hz (A4)\n")
    
    # Demo different moods
    moods_to_test = [
        ("bright", 0.5),
        ("dark", 0.5),
        ("warm", 0.5),
        ("building", 0.5),
        ("tense", 0.5),
        ("anxious", 0.5),
        ("ominous", 0.5),
        # Combined moods
        (["dark", "tense"], 0.5),
        (["warm", "building"], 0.5),
    ]
    
    print("--- Single moods at intensity=0.5 ---")
    
    wave_indices = []
    
    for moods, intensity in moods_to_test:
        # Get the frequency from mood
        freq = gen.get_tone(moods=moods, intensity=intensity)
        
        # Log the tone selection
        logger.log_tone(
            moods=moods,
            intensity=intensity,
            result_frequency=freq,
        )
        
        # Format mood name for display
        mood_name = moods if isinstance(moods, str) else "+".join(moods)
        print(f"  {mood_name:20} → {freq:.2f} Hz")

    print("\n--- CONTINUOUS intensity demo (bright) ---")
    print("  Intensity sweeps smoothly from 0.0 (root) to 1.0 (full effect):\n")
    
    for intensity in [0.0, 0.25, 0.5, 0.75, 1.0]:
        freq = gen.get_tone(moods="bright", intensity=intensity)
        bar = "█" * int(intensity * 10)
        print(f"  intensity={intensity:.2f}  [{bar:<10}]  → {freq:.2f} Hz")

    print("\n--- CONTINUOUS intensity demo (dark) ---")
    print("  Dark pushes frequency DOWN as intensity rises:\n")
    
    for intensity in [0.0, 0.25, 0.5, 0.75, 1.0]:
        freq = gen.get_tone(moods="dark", intensity=intensity)
        bar = "█" * int(intensity * 10)
        print(f"  intensity={intensity:.2f}  [{bar:<10}]  → {freq:.2f} Hz")
    
    print("\n--- Generating audio sequence ---\n")
    
    # Build a sequence: root → bright → dark → tense → root
    sequence_moods = [
        None,           # root
        "bright",       # bright
        "dark",         # dark
        "tense",        # tense
        None,           # back to root
    ]
    
    samples = []
    
    for i, mood in enumerate(sequence_moods):
        if mood is None:
            freq = root_freq
            mood_label = "root"
        else:
            freq = gen.get_tone(mood)
            mood_label = mood
            logger.log_tone(moods=mood, intensity=0.5, result_frequency=freq)
        
        print(f"  [{i+1}] {mood_label}: {freq:.2f} Hz")
        
        # Generate wave
        wave = gen.generate_harmonic_wave(duration=duration, frequency=freq)
        idx = logger.log_wave(
            wave_type="harmonic",
            frequency=freq,
            duration=duration,
            mood=mood_label,
        )
        wave_indices.append(idx)
        samples.append(wave)
    
    # Combine all samples
    final_sample = gen.append_bulk(samples)
    logger.log_operation(
        operation="append",
        inputs=wave_indices,
        description="Mood progression sequence",
    )
    
    # Play
    print("\n  Playing sequence...")
    gen.play(final_sample)
    
    # Save audio
    output_filename = f"mood_demo_{SAMPLE_RATE}Hz.wav"
    gen.save(output_filename, final_sample)
    logger.log_output(filename=output_filename)
    
    # Save session log
    logger.print_summary()
    session_file = logger.save()
    
    print(f"Audio saved to: samples/{output_filename}")
    print(f"Session log: {session_file}")
    print("\nYou can reload this session later to recreate the exact same sounds!")


def demo_combined_moods():
    """
    Demonstrate combining moods with different intensities.
    """
    root_freq = 440.0
    duration = 1.5
    
    gen = Knet21GenCoF(
        root_frequency=root_freq,
        sample_rate=SAMPLE_RATE,
        sample_path=SAMPLE_PATH,
    )
    
    logger = SessionLogger(session_name="combined_moods_demo")
    logger.set_metadata(
        sample_rate=SAMPLE_RATE,
        root_frequency=root_freq,
    )
    
    print("\n=== Combined Moods Demo ===\n")
    
    # Test combining different moods
    combinations = [
        # Mood combo, intensity, description
        (["bright"], 0.5, "Just bright"),
        (["dark"], 0.5, "Just dark"),
        (["bright", "tense"], 0.5, "Bright + Tense = anxious brightness"),
        (["dark", "tense"], 0.5, "Dark + Tense = ominous"),
        (["warm", "bright"], 0.5, "Warm + Bright = warm highs"),
        (["building", "dark"], 0.5, "Building + Dark = rising darkness"),
    ]
    
    samples = []
    wave_indices = []
    
    for moods, intensity, desc in combinations:
        freq = gen.get_tone(moods=moods, intensity=intensity)
        
        logger.log_tone(moods=moods, intensity=intensity, result_frequency=freq)
        
        mood_str = "+".join(moods)
        print(f"  {mood_str:25} → {freq:7.2f} Hz  ({desc})")
        
        wave = gen.generate_harmonic_wave(duration=duration, frequency=freq)
        idx = logger.log_wave(
            wave_type="harmonic",
            frequency=freq,
            duration=duration,
            moods=moods,
            description=desc,
        )
        wave_indices.append(idx)
        samples.append(wave)
    
    # Play sequence
    final_sample = gen.append_bulk(samples)
    logger.log_operation(operation="append", inputs=wave_indices)
    
    print("\n  Playing combined moods sequence...")
    gen.play(final_sample)
    
    # Save
    output_filename = "combined_moods_demo.wav"
    gen.save(output_filename, final_sample)
    logger.log_output(filename=output_filename)
    logger.save()
    
    print(f"\n  Saved to: samples/{output_filename}")


def demo_intensity_sweep():
    """
    Play ALL moods at ALL intensities - the full sonic palette.
    Each mood plays through intensities 0.0 → 0.25 → 0.5 → 0.75 → 1.0
    """
    root_freq = 440.0
    duration = 0.8  # shorter notes for faster demo
    
    gen = Knet21GenCoF(
        root_frequency=root_freq,
        sample_rate=SAMPLE_RATE,
        sample_path=SAMPLE_PATH,
    )
    
    logger = SessionLogger(session_name="intensity_sweep")
    logger.set_metadata(
        sample_rate=SAMPLE_RATE,
        root_frequency=root_freq,
        description="Full mood × intensity sweep",
    )
    
    moods = ["bright", "dark", "warm", "building", "tense", "anxious", "ominous"]
    intensities = [0.0, 0.25, 0.5, 0.75, 1.0]
    
    print("=== FULL INTENSITY SWEEP ===")
    print(f"Root: {root_freq} Hz | Duration per tone: {duration}s")
    print(f"Total tones: {len(moods)} moods × {len(intensities)} intensities = {len(moods) * len(intensities)}")
    print("=" * 50)
    
    samples = []
    wave_indices = []
    
    for mood in moods:
        print(f"\n▶ {mood.upper()}")
        
        for intensity in intensities:
            freq = gen.get_tone(moods=mood, intensity=intensity)
            bar = "█" * int(intensity * 10)
            print(f"    {intensity:.2f} [{bar:<10}] → {freq:7.2f} Hz")
            
            # Generate wave
            wave = gen.generate_harmonic_wave(duration=duration, frequency=freq)
            idx = logger.log_wave(
                wave_type="harmonic",
                frequency=freq,
                duration=duration,
                mood=mood,
                intensity=intensity,
            )
            wave_indices.append(idx)
            samples.append(wave)
            
            logger.log_tone(moods=mood, intensity=intensity, result_frequency=freq)
    
    # Combine and play
    print("\n" + "=" * 50)
    print("Building audio...")
    final_sample = gen.append_bulk(samples)
    logger.log_operation(operation="append", inputs=wave_indices, description="Full intensity sweep")
    
    total_duration = len(samples) * duration
    print(f"Total duration: {total_duration:.1f}s")
    print("\n🔊 Playing full sweep...")
    gen.play(final_sample)
    
    # Save
    output_filename = "intensity_sweep_full.wav"
    gen.save(output_filename, final_sample)
    logger.log_output(filename=output_filename)
    logger.save()
    
    print(f"\n✓ Saved to: samples/{output_filename}")


if __name__ == "__main__":
    demo_intensity_sweep()