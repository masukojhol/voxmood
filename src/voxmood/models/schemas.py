"""Pydantic schemas for request/response validation.

Think of these like data classes in Kotlin or structs in Swift.
They define the shape of data and automatically validate it.
"""

from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class EmotionType(str, Enum):
    """Supported emotion types."""

    HAPPY = "happy"
    SAD = "sad"
    ANGRY = "angry"
    FEARFUL = "fearful"
    NEUTRAL = "neutral"
    SURPRISED = "surprised"
    DISGUSTED = "disgusted"


class AnalysisStatus(str, Enum):
    """Status of an analysis job."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class EnergyLevel(str, Enum):
    """Voice energy levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# ----- Response Models -----


class EmotionScores(BaseModel):
    """Confidence scores for each emotion."""

    happy: float = Field(ge=0, le=1, description="Confidence score for happy")
    sad: float = Field(ge=0, le=1, description="Confidence score for sad")
    angry: float = Field(ge=0, le=1, description="Confidence score for angry")
    fearful: float = Field(ge=0, le=1, description="Confidence score for fearful")
    neutral: float = Field(ge=0, le=1, description="Confidence score for neutral")
    surprised: float = Field(ge=0, le=1, description="Confidence score for surprised")
    disgusted: float = Field(ge=0, le=1, description="Confidence score for disgusted")


class OverallEmotion(BaseModel):
    """Primary emotion detection result."""

    primary: EmotionType = Field(description="Most likely emotion")
    confidence: float = Field(ge=0, le=1, description="Confidence of primary emotion")
    all_emotions: EmotionScores = Field(description="Scores for all emotions")


class VocalMetrics(BaseModel):
    """Extracted vocal characteristics."""

    average_pitch_hz: float = Field(description="Average pitch in Hz")
    pitch_variation: float = Field(description="Variation in pitch")
    energy_level: EnergyLevel = Field(description="Overall energy level")
    speaking_rate_wpm: int = Field(description="Estimated words per minute")
    pause_ratio: float = Field(ge=0, le=1, description="Ratio of pauses to speech")


class TimelineSegment(BaseModel):
    """Emotion for a time segment of the audio."""

    start: float = Field(ge=0, description="Start time in seconds")
    end: float = Field(gt=0, description="End time in seconds")
    emotion: EmotionType = Field(description="Detected emotion for segment")
    confidence: float = Field(ge=0, le=1, description="Confidence score")


class AnalysisResponse(BaseModel):
    """Complete analysis response."""

    id: UUID = Field(default_factory=uuid4, description="Unique analysis ID")
    status: AnalysisStatus = Field(description="Analysis status")
    duration_seconds: float = Field(ge=0, description="Audio duration in seconds")
    overall_emotion: OverallEmotion = Field(description="Primary emotion result")
    vocal_metrics: VocalMetrics = Field(description="Extracted vocal metrics")
    timeline: list[TimelineSegment] = Field(
        default_factory=list, description="Segment-wise emotion breakdown"
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow, description="Analysis timestamp"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "completed",
                "duration_seconds": 12.5,
                "overall_emotion": {
                    "primary": "happy",
                    "confidence": 0.85,
                    "all_emotions": {
                        "happy": 0.85,
                        "sad": 0.03,
                        "angry": 0.02,
                        "fearful": 0.01,
                        "neutral": 0.07,
                        "surprised": 0.01,
                        "disgusted": 0.01,
                    },
                },
                "vocal_metrics": {
                    "average_pitch_hz": 165.4,
                    "pitch_variation": 23.5,
                    "energy_level": "medium",
                    "speaking_rate_wpm": 142,
                    "pause_ratio": 0.15,
                },
                "timeline": [
                    {
                        "start": 0.0,
                        "end": 3.2,
                        "emotion": "neutral",
                        "confidence": 0.78,
                    }
                ],
                "created_at": "2025-01-15T10:30:00Z",
            }
        }


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(description="Service status")
    service: str = Field(description="Service name")
    version: str = Field(description="API version")


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str = Field(description="Error type")
    message: str = Field(description="Human-readable error message")
    detail: str | None = Field(default=None, description="Additional details")
