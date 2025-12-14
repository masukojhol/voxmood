"""Audio analysis service.

Orchestrates the complete analysis pipeline:
1. Load and preprocess audio
2. Extract vocal metrics
3. Run emotion detection
4. Return combined results
"""

import logging
from datetime import datetime
from uuid import uuid4

from ..core import (
    analyze_vocals,
    load_audio_from_bytes,
    predict_emotion,
)
from ..models import AnalysisResponse, AnalysisStatus
from ..utils import AudioProcessingError, ModelError, VoxMoodError

logger = logging.getLogger(__name__)


async def analyze_audio(audio_bytes: bytes) -> AnalysisResponse:
    """
    Perform complete audio analysis.

    Args:
        audio_bytes: Raw audio file bytes

    Returns:
        AnalysisResponse with emotion and vocal analysis

    Raises:
        VoxMoodError: If analysis fails
    """
    analysis_id = uuid4()
    logger.info(f"Starting analysis {analysis_id}")

    try:
        # Step 1: Load and preprocess audio
        logger.debug("Loading audio...")
        audio_data = load_audio_from_bytes(audio_bytes)
        logger.debug(f"Audio loaded: {audio_data.duration:.2f}s, {audio_data.sample_rate}Hz")

        # Step 2: Extract vocal metrics
        logger.debug("Analyzing vocals...")
        vocal_metrics = analyze_vocals(audio_data)
        logger.debug(f"Vocal metrics: pitch={vocal_metrics.average_pitch_hz}Hz")

        # Step 3: Run emotion detection
        logger.debug("Detecting emotions...")
        emotion_result = predict_emotion(audio_data)
        logger.debug(f"Emotion: {emotion_result.primary} ({emotion_result.confidence})")

        # Build response
        return AnalysisResponse(
            id=analysis_id,
            status=AnalysisStatus.COMPLETED,
            duration_seconds=round(audio_data.duration, 2),
            overall_emotion=emotion_result,
            vocal_metrics=vocal_metrics,
            timeline=[],  # Timeline analysis not implemented in MVP
            created_at=datetime.utcnow(),
        )

    except (AudioProcessingError, ModelError) as e:
        logger.error(f"Analysis failed: {e.message}")
        raise

    except Exception as e:
        logger.exception("Unexpected error during analysis")
        raise VoxMoodError(
            message="Analysis failed",
            detail=str(e),
        )
