"""Audio analysis endpoint."""

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from ...models import AnalysisResponse, ErrorResponse
from ...services import analyze_audio as run_analysis
from ...utils import (
    AudioProcessingError,
    FileTooLargeError,
    ModelError,
    UnsupportedFormatError,
    VoxMoodError,
)

router = APIRouter()

# Supported audio formats
SUPPORTED_FORMATS = {
    "audio/wav",
    "audio/x-wav",
    "audio/wave",
    "audio/mpeg",
    "audio/mp3",
    "audio/webm",
    "audio/mp4",
    "audio/x-m4a",
}

# File extensions mapping
SUPPORTED_EXTENSIONS = {".wav", ".mp3", ".webm", ".m4a", ".mp4"}

# Max file size: 50MB
MAX_FILE_SIZE = 50 * 1024 * 1024


def validate_audio_file(file: UploadFile) -> None:
    """Validate uploaded audio file."""
    # Check content type
    content_type = file.content_type or ""
    filename = file.filename or ""
    extension = "." + filename.split(".")[-1].lower() if "." in filename else ""

    # Validate format (check both content type and extension)
    is_valid_content_type = content_type in SUPPORTED_FORMATS
    is_valid_extension = extension in SUPPORTED_EXTENSIONS

    if not (is_valid_content_type or is_valid_extension):
        raise UnsupportedFormatError(
            message="Unsupported audio format",
            detail=f"Received: {content_type or extension}. "
            f"Supported formats: WAV, MP3, WebM, M4A",
        )


@router.post(
    "/analyze",
    response_model=AnalysisResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid request"},
        413: {"model": ErrorResponse, "description": "File too large"},
        415: {"model": ErrorResponse, "description": "Unsupported format"},
        500: {"model": ErrorResponse, "description": "Analysis failed"},
    },
)
async def analyze_audio(
    file: UploadFile = File(..., description="Audio file to analyze"),
) -> AnalysisResponse:
    """
    Upload and analyze an audio file.

    Accepts audio files in WAV, MP3, WebM, or M4A format.
    Returns emotion analysis with confidence scores and vocal metrics.

    **Max file size:** 50MB
    """
    try:
        # Validate file format
        validate_audio_file(file)

        # Read file content
        content = await file.read()

        # Check file size
        if len(content) > MAX_FILE_SIZE:
            raise FileTooLargeError(
                message="File too large",
                detail=f"Max size: {MAX_FILE_SIZE // (1024 * 1024)}MB, "
                f"received: {len(content) // (1024 * 1024)}MB",
            )

        # Run the analysis pipeline
        result = await run_analysis(content)
        return result

    except UnsupportedFormatError as e:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail={"error": "unsupported_format", "message": e.message, "detail": e.detail},
        )

    except FileTooLargeError as e:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail={"error": "file_too_large", "message": e.message, "detail": e.detail},
        )

    except AudioProcessingError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "audio_processing_error", "message": e.message, "detail": e.detail},
        )

    except ModelError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "model_error", "message": e.message, "detail": e.detail},
        )

    except VoxMoodError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "analysis_failed", "message": e.message, "detail": e.detail},
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "analysis_failed",
                "message": "Failed to analyze audio",
                "detail": str(e),
            },
        )
