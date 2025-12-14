"""Core processing module."""

from .audio_processor import (
    AudioData,
    load_audio_from_bytes,
    get_audio_duration,
    normalize_audio,
    trim_silence,
)
from .emotion_model import (
    EmotionClassifier,
    get_classifier,
    predict_emotion,
)
from .vocal_analyzer import (
    analyze_vocals,
    extract_pitch,
    extract_energy,
    estimate_speaking_rate,
    calculate_pause_ratio,
)

__all__ = [
    "AudioData",
    "load_audio_from_bytes",
    "get_audio_duration",
    "normalize_audio",
    "trim_silence",
    "EmotionClassifier",
    "get_classifier",
    "predict_emotion",
    "analyze_vocals",
    "extract_pitch",
    "extract_energy",
    "estimate_speaking_rate",
    "calculate_pause_ratio",
]
