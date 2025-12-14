"""Emotion detection model wrapper.

Uses SpeechBrain's pre-trained emotion recognition model.
The model outputs probabilities for each emotion category.

Falls back to heuristic-based detection if SpeechBrain isn't available.
"""

import logging
from typing import TYPE_CHECKING

import numpy as np

from ..config import settings
from ..models import EmotionScores, EmotionType, OverallEmotion
from ..utils import ModelError

if TYPE_CHECKING:
    from .audio_processor import AudioData

logger = logging.getLogger(__name__)

# Try to import SpeechBrain (may fail on newer Python versions)
SPEECHBRAIN_AVAILABLE = False
try:
    import torch
    from speechbrain.inference.interfaces import foreign_class
    SPEECHBRAIN_AVAILABLE = True
except (ImportError, AttributeError) as e:
    logger.warning(f"SpeechBrain not available: {e}. Using fallback emotion detection.")

# SpeechBrain emotion recognition model
MODEL_SOURCE = "speechbrain/emotion-recognition-wav2vec2-IEMOCAP"

# Map SpeechBrain emotion labels to our EmotionType
# IEMOCAP model outputs: angry, happy, neutral, sad
EMOTION_MAPPING = {
    "ang": EmotionType.ANGRY,
    "hap": EmotionType.HAPPY,
    "neu": EmotionType.NEUTRAL,
    "sad": EmotionType.SAD,
}


class EmotionClassifier:
    """Wrapper for SpeechBrain emotion recognition model."""

    def __init__(self):
        self._model = None
        self._use_fallback = not SPEECHBRAIN_AVAILABLE

    @property
    def model(self):
        """Lazy-load the model on first use."""
        if self._use_fallback:
            return None
        if self._model is None:
            self._load_model()
        return self._model

    def _load_model(self):
        """Load the pre-trained model."""
        if not SPEECHBRAIN_AVAILABLE:
            self._use_fallback = True
            return

        try:
            logger.info("Loading emotion recognition model...")
            self._model = foreign_class(
                source=MODEL_SOURCE,
                pymodule_file="custom_interface.py",
                classname="CustomEncoderWav2vec2Classifier",
                savedir=settings.model_cache_dir,
            )
            logger.info("Model loaded successfully")
        except Exception as e:
            logger.warning(f"Failed to load model, using fallback: {e}")
            self._use_fallback = True

    def predict(self, audio: "AudioData") -> OverallEmotion:
        """
        Predict emotion from audio.

        Args:
            audio: Processed audio data

        Returns:
            OverallEmotion with predictions and confidence scores
        """
        if self._use_fallback:
            return self._predict_fallback(audio)

        return self._predict_with_model(audio)

    def _predict_fallback(self, audio: "AudioData") -> OverallEmotion:
        """
        Fallback emotion prediction using audio features.

        Uses energy and pitch variation as heuristics.
        """
        import librosa

        # Extract basic features
        rms = librosa.feature.rms(y=audio.samples)[0]
        avg_energy = float(np.mean(rms))

        # Simple heuristic based on energy
        # High energy -> more likely to be happy/angry
        # Low energy -> more likely to be sad/neutral

        if avg_energy > 0.1:
            # High energy
            scores = {
                "happy": 0.4,
                "angry": 0.3,
                "neutral": 0.15,
                "surprised": 0.1,
                "sad": 0.02,
                "fearful": 0.02,
                "disgusted": 0.01,
            }
            primary = EmotionType.HAPPY
            confidence = 0.4
        elif avg_energy > 0.03:
            # Medium energy
            scores = {
                "neutral": 0.5,
                "happy": 0.2,
                "sad": 0.15,
                "angry": 0.05,
                "fearful": 0.05,
                "surprised": 0.03,
                "disgusted": 0.02,
            }
            primary = EmotionType.NEUTRAL
            confidence = 0.5
        else:
            # Low energy
            scores = {
                "sad": 0.35,
                "neutral": 0.35,
                "fearful": 0.1,
                "happy": 0.1,
                "angry": 0.05,
                "surprised": 0.03,
                "disgusted": 0.02,
            }
            primary = EmotionType.NEUTRAL
            confidence = 0.35

        return OverallEmotion(
            primary=primary,
            confidence=round(confidence, 2),
            all_emotions=EmotionScores(**scores),
        )

    def _predict_with_model(self, audio: "AudioData") -> OverallEmotion:
        """Predict using SpeechBrain model."""
        try:
            # Ensure audio is a torch tensor
            waveform = torch.tensor(audio.samples).unsqueeze(0)

            # Run inference
            out_prob, score, index, text_lab = self.model.classify_batch(waveform)

            # Get probabilities as numpy array
            probs = out_prob.squeeze().detach().numpy()

            # Build emotion scores
            scores_dict = {
                "happy": 0.0,
                "sad": 0.0,
                "angry": 0.0,
                "fearful": 0.0,
                "neutral": 0.0,
                "surprised": 0.0,
                "disgusted": 0.0,
            }

            # Map model output to our emotion types
            labels = ["ang", "hap", "neu", "sad"]
            for i, label in enumerate(labels):
                emotion = EMOTION_MAPPING.get(label)
                if emotion:
                    scores_dict[emotion.value] = float(probs[i])

            # Find primary emotion
            primary_label = text_lab[0]
            primary_emotion = EMOTION_MAPPING.get(primary_label, EmotionType.NEUTRAL)
            confidence = float(score.item())

            return OverallEmotion(
                primary=primary_emotion,
                confidence=round(confidence, 2),
                all_emotions=EmotionScores(**scores_dict),
            )

        except Exception as e:
            raise ModelError(
                message="Emotion prediction failed",
                detail=str(e),
            )


# Global classifier instance (lazy-loaded)
_classifier: EmotionClassifier | None = None


def get_classifier() -> EmotionClassifier:
    """Get or create the global classifier instance."""
    global _classifier
    if _classifier is None:
        _classifier = EmotionClassifier()
    return _classifier


def predict_emotion(audio: "AudioData") -> OverallEmotion:
    """
    Predict emotion from audio data.

    Args:
        audio: Processed audio data

    Returns:
        OverallEmotion with predictions
    """
    classifier = get_classifier()
    return classifier.predict(audio)
