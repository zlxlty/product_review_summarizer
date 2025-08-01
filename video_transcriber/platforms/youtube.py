"""YouTube platform implementation."""

from typing import List, Optional
from pathlib import Path
import yt_dlp
from youtubesearchpython import VideosSearch

from .base import Platform, VideoInfo
from ..exceptions import SearchError, DownloadError


class YouTubePlatform(Platform):
    """YouTube platform implementation."""
    
    def __init__(self):
        super().__init__("youtube")
    
    def search(self, query: str, max_results: int = 3) -> List[VideoInfo]:
        """
        Search YouTube for videos.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of VideoInfo objects
            
        Raises:
            SearchError: If search fails
        """
        try:
            self.logger.info(f"Searching YouTube for: {query}")
            search_query = f"{query} review"
            videos_search = VideosSearch(search_query, limit=max_results)
            results = videos_search.result()
            
            video_list = []
            for video in results.get('result', []):
                info = VideoInfo(
                    id=video['id'],
                    title=video['title'],
                    url=video['link'],
                    channel=video['channel']['name'],
                    platform=self.name,
                    duration=video.get('duration', 'Unknown'),
                    views=video.get('viewCount', {}).get('text', 'Unknown')
                )
                video_list.append(info)
                self.logger.debug(f"Found video: {info}")
            
            self.logger.info(f"Found {len(video_list)} videos on YouTube")
            return video_list
            
        except Exception as e:
            self.logger.error(f"YouTube search error: {e}")
            raise SearchError(f"Failed to search YouTube: {e}") from e
    
    def download_audio(self, video_info: VideoInfo, output_dir: Path) -> Optional[Path]:
        """
        Download audio from YouTube video.
        
        Args:
            video_info: Video information
            output_dir: Directory to save audio
            
        Returns:
            Path to downloaded audio file
            
        Raises:
            DownloadError: If download fails
        """
        try:
            output_path = output_dir / f"{video_info.id}.mp3"
            
            # Check if already exists
            if output_path.exists():
                self.logger.info(f"Audio already exists: {output_path}")
                return output_path
            
            # Prepare download options
            ydl_opts = self.get_download_options()
            ydl_opts.update({
                'outtmpl': str(output_dir / f"{video_info.id}.%(ext)s"),
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'referer': 'https://www.youtube.com/',
                'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
            })
            
            self.logger.info(f"Downloading audio from: {video_info.url}")
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([video_info.url])
            
            if output_path.exists():
                self.logger.info(f"Audio downloaded successfully: {output_path}")
                return output_path
            else:
                raise DownloadError("Downloaded file not found")
                
        except yt_dlp.utils.DownloadError as e:
            error_msg = str(e)
            
            # Check for common errors
            if "Sign in to confirm" in error_msg:
                self.logger.error(
                    "YouTube requires authentication. "
                    "Please export YouTube cookies to 'youtube_cookies.txt'"
                )
                raise DownloadError(
                    "YouTube authentication required. See documentation for cookie export instructions."
                ) from e
            
            self.logger.error(f"YouTube download error: {error_msg}")
            raise DownloadError(f"Failed to download from YouTube: {error_msg}") from e
            
        except Exception as e:
            self.logger.error(f"Unexpected download error: {e}")
            raise DownloadError(f"Unexpected error during download: {e}") from e