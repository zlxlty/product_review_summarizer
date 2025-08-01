"""
Video Transcriber - A tool for transcribing and summarizing video reviews.

This package provides functionality to search, download, transcribe, and summarize
video reviews from YouTube and Bilibili platforms.
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .core.transcriber import VideoTranscriber

__all__ = ["VideoTranscriber"]