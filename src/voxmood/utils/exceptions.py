"""Custom exceptions for VoxMood."""


class VoxMoodError(Exception):
    """Base exception for VoxMood."""

    def __init__(self, message: str, detail: str | None = None):
        self.message = message
        self.detail = detail
        super().__init__(message)


class AudioProcessingError(VoxMoodError):
    """Raised when audio processing fails."""

    pass


class UnsupportedFormatError(VoxMoodError):
    """Raised when audio format is not supported."""

    pass


class ModelError(VoxMoodError):
    """Raised when ML model inference fails."""

    pass


class FileTooLargeError(VoxMoodError):
    """Raised when uploaded file exceeds size limit."""

    pass
