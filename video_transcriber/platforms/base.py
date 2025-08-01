"""Base classes for platform implementations."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from pathlib import Path
import logging


@dataclass
class VideoInfo:
    """Information about a video."""
    
    id: str
    title: str
    url: str
    channel: str
    platform: str
    duration: str = "Unknown"
    views: str = "Unknown"
    
    def __str__(self) -> str:
        return f"[{self.platform}] {self.title} by {self.channel}"


class Platform(ABC):
    """Abstract base class for video platforms."""
    
    def __init__(self, name: str, logger: Optional[logging.Logger] = None):
        """
        Initialize platform.
        
        Args:
            name: Platform name
            logger: Logger instance
        """
        self.name = name
        self.logger = logger or logging.getLogger(self.__class__.__name__)
    
    @abstractmethod
    def search(self, query: str, max_results: int = 3) -> List[VideoInfo]:
        """
        Search for videos on the platform.
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            List of VideoInfo objects
            
        Raises:
            SearchError: If search fails
        """
        pass
    
    @abstractmethod
    def download_audio(self, video_info: VideoInfo, output_dir: Path) -> Optional[Path]:
        """
        Download audio from a video.
        
        Args:
            video_info: Video information
            output_dir: Directory to save audio file
            
        Returns:
            Path to downloaded audio file, or None if failed
            
        Raises:
            DownloadError: If download fails
        """
        pass
    
    def get_cookies_file(self) -> Optional[Path]:
        """
        Get platform-specific cookies file path.
        
        Returns:
            Path to cookies file if it exists, None otherwise
        """
        cookies_file = Path(f"{self.name.lower()}_cookies.txt")
        return cookies_file if cookies_file.exists() else None
    
    def get_download_options(self) -> Dict[str, Any]:
        """
        Get common download options for yt-dlp.
        
        Returns:
            Dictionary of yt-dlp options
        """
        options = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'quiet': True,
            'no_warnings': True,
            'no_check_certificate': True,
        }
        
        cookies_file = self.get_cookies_file()
        if cookies_file:
            options['cookiefile'] = str(cookies_file)
            self.logger.info(f"Using cookies file: {cookies_file}")
        
        return options