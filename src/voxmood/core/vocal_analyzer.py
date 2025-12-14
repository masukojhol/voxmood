"""Vocal characteristics analyzer.

Extracts vocal metrics from audio:
- Pitch (fundamental frequency)
- Energy levels
- Speaking rate estimation
- Pause detection
"""

import numpy as np
import librosa

from ..models import EnergyLevel, VocalMetrics
from .audio_processor import AudioData


def extract_pitch(audio: AudioData) -> tuple[float, float]:
    """
    Extract average pitch and variation from audio.

    Args:
        audio: Processed audio data

    Returns:
        Tuple of (average_pitch_hz, pitch_variation)
    """
    # Use pyin for pitch tracking (better for speech)
    f0, voiced_flag, voiced_probs = librosa.pyin(
        audio.samples,
        fmin=librosa.note_to_hz("C2"),  # ~65 Hz (low male voice)
        fmax=librosa.note_to_hz("C7"),  # ~2093 Hz (high female voice)
        sr=audio.sample_rate,
    )

    # Filter out unvoiced frames (NaN values)
    voiced_f0 = f0[~np.isnan(f0)]

    if len(voiced_f0) == 0:
        return 0.0, 0.0

    average_pitch = float(np.mean(voiced_f0))
    pitch_variation = float(np.std(voiced_f0))

    return average_pitch, pitch_variation


def extract_energy(audio: AudioData) -> EnergyLevel:
    """
    Classify overall energy level of the audio.

    Args:
        audio: Processed audio data

    Returns:
        EnergyLevel enum (LOW, MEDIUM, HIGH)
    """
    # Calculate RMS energy
    rms = librosa.feature.rms(y=audio.samples)[0]
    avg_rms = float(np.mean(rms))

    # Classify based on thresholds
    # These thresholds are empirical and may need tuning
    if avg_rms < 0.02:
        return EnergyLevel.LOW
    elif avg_rms < 0.08:
        return EnergyLevel.MEDIUM
    else:
        return EnergyLevel.HIGH


def estimate_speaking_rate(audio: AudioData) -> int:
    """
    Estimate speaking rate in words per minute.

    Uses syllable detection as proxy for word count.

    Args:
        audio: Processed audio data

    Returns:
        Estimated words per minute
    """
    # Use onset detection as proxy for syllables
    onset_env = librosa.onset.onset_strength(
        y=audio.samples, sr=audio.sample_rate
    )
    onsets = librosa.onset.onset_detect(
        onset_envelope=onset_env, sr=audio.sample_rate
    )

    # Estimate: ~1.5 syllables per word on average
    syllable_count = len(onsets)
    word_estimate = syllable_count / 1.5

    # Convert to words per minute
    if audio.duration > 0:
        wpm = int((word_estimate / audio.duration) * 60)
        # Clamp to reasonable range (50-300 WPM)
        return max(50, min(300, wpm))
    return 0


def calculate_pause_ratio(audio: AudioData, threshold_db: float = -40) -> float:
    """
    Calculate ratio of silence/pauses to total duration.

    Args:
        audio: Processed audio data
        threshold_db: dB threshold below which is considered silence

    Returns:
        Ratio of pause duration to total duration (0-1)
    """
    # Convert to dB
    S = librosa.feature.rms(y=audio.samples)[0]

    # Avoid log(0) by adding small epsilon
    S_db = librosa.amplitude_to_db(S + 1e-10)

    # Count frames below threshold
    silent_frames = np.sum(S_db < threshold_db)
    total_frames = len(S_db)

    if total_frames == 0:
        return 0.0

    return float(silent_frames / total_frames)


def analyze_vocals(audio: AudioData) -> VocalMetrics:
    """
    Extract all vocal metrics from audio.

    Args:
        audio: Processed audio data

    Returns:
        VocalMetrics with all extracted features
    """
    avg_pitch, pitch_var = extract_pitch(audio)
    energy = extract_energy(audio)
    speaking_rate = estimate_speaking_rate(audio)
    pause_ratio = calculate_pause_ratio(audio)

    return VocalMetrics(
        average_pitch_hz=round(avg_pitch, 1),
        pitch_variation=round(pitch_var, 1),
        energy_level=energy,
        speaking_rate_wpm=speaking_rate,
        pause_ratio=round(pause_ratio, 2),
    )
