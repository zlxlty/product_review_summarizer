"""Custom exceptions for the video transcriber."""


class VideoTranscriberError(Exception):
    """Base exception for all video transcriber errors."""
    pass


class PlatformError(VideoTranscriberError):
    """Base exception for platform-specific errors."""
    pass


class SearchError(PlatformError):
    """Raised when video search fails."""
    pass


class DownloadError(PlatformError):
    """Raised when video download fails."""
    pass


class TranscriptionError(VideoTranscriberError):
    """Raised when transcription fails."""
    pass


class SummarizationError(VideoTranscriberError):
    """Raised when summarization fails."""
    pass


class ConfigurationError(VideoTranscriberError):
    """Raised when configuration is invalid."""
    pass