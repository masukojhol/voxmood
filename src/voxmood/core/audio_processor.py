"""Audio preprocessing using librosa.

This module handles:
- Loading audio files from bytes
- Converting to consistent format (mono, 16kHz)
- Extracting duration and basic info
"""

import io
from dataclasses import dataclass

import librosa
import numpy as np
import soundfile as sf

from ..utils import AudioProcessingError


@dataclass
class AudioData:
    """Processed audio data container."""

    samples: np.ndarray  # Audio samples as numpy array
    sample_rate: int  # Sample rate in Hz
    duration: float  # Duration in seconds
    channels: int  # Number of channels (1 = mono)


# Target sample rate for processing (16kHz is standard for speech)
TARGET_SAMPLE_RATE = 16000


def load_audio_from_bytes(audio_bytes: bytes) -> AudioData:
    """
    Load audio from bytes into a normalized format.

    Args:
        audio_bytes: Raw audio file bytes

    Returns:
        AudioData with samples at 16kHz mono

    Raises:
        AudioProcessingError: If audio cannot be loaded
    """
    try:
        # Create a file-like object from bytes
        audio_file = io.BytesIO(audio_bytes)

        # Load with librosa (handles format conversion automatically)
        # sr=None preserves original sample rate initially
        samples, original_sr = librosa.load(audio_file, sr=None, mono=False)

        # Handle stereo -> mono conversion
        if samples.ndim > 1:
            samples = librosa.to_mono(samples)

        # Resample to target rate if needed
        if original_sr != TARGET_SAMPLE_RATE:
            samples = librosa.resample(
                samples, orig_sr=original_sr, target_sr=TARGET_SAMPLE_RATE
            )

        # Calculate duration
        duration = len(samples) / TARGET_SAMPLE_RATE

        return AudioData(
            samples=samples,
            sample_rate=TARGET_SAMPLE_RATE,
            duration=duration,
            channels=1,
        )

    except Exception as e:
        raise AudioProcessingError(
            message="Failed to load audio file",
            detail=str(e),
        )


def get_audio_duration(audio_bytes: bytes) -> float:
    """
    Get duration of audio file without full processing.

    Args:
        audio_bytes: Raw audio file bytes

    Returns:
        Duration in seconds
    """
    try:
        audio_file = io.BytesIO(audio_bytes)
        info = sf.info(audio_file)
        return info.duration
    except Exception:
        # Fallback: load and measure
        audio_data = load_audio_from_bytes(audio_bytes)
        return audio_data.duration


def normalize_audio(samples: np.ndarray) -> np.ndarray:
    """
    Normalize audio samples to [-1, 1] range.

    Args:
        samples: Audio samples

    Returns:
        Normalized samples
    """
    max_val = np.max(np.abs(samples))
    if max_val > 0:
        return samples / max_val
    return samples


def trim_silence(
    samples: np.ndarray,
    sample_rate: int = TARGET_SAMPLE_RATE,
    top_db: int = 20,
) -> np.ndarray:
    """
    Remove silence from beginning and end of audio.

    Args:
        samples: Audio samples
        sample_rate: Sample rate
        top_db: Threshold in dB below peak to consider as silence

    Returns:
        Trimmed audio samples
    """
    trimmed, _ = librosa.effects.trim(samples, top_db=top_db)
    return trimmed
