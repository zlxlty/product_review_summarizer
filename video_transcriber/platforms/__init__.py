"""Platform-specific implementations for video search and download."""

from .base import Platform, VideoInfo
from .youtube import YouTubePlatform
from .bilibili import BilibiliPlatform

__all__ = ["Platform", "VideoInfo", "YouTubePlatform", "BilibiliPlatform"]