"""Bilibili platform implementation."""

from typing import List, Optional, Dict, Any
from pathlib import Path
from urllib.parse import quote
import ssl
import urllib3
import yt_dlp
import requests
import subprocess
import os

from .base import Platform, VideoInfo
from ..exceptions import SearchError, DownloadError

# Disable SSL warnings for Bilibili
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class BilibiliPlatform(Platform):
    """Bilibili platform implementation."""
    
    def __init__(self):
        super().__init__("bilibili")
        self.search_terms = ["测评", "review", "评测", "开箱", "体验"]
    
    def search(self, query: str, max_results: int = 3) -> List[VideoInfo]:
        """
        Search Bilibili for videos.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of VideoInfo objects
            
        Raises:
            SearchError: If search fails
        """
        # Try multiple search methods
        for method in [self._search_with_ytdlp, self._search_with_api]:
            try:
                results = method(query, max_results)
                if results:
                    return results
            except Exception as e:
                self.logger.debug(f"Search method {method.__name__} failed: {e}")
        
        # Try with alternative search terms
        for term in self.search_terms:
            search_query = f"{query} {term}"
            for method in [self._search_with_ytdlp, self._search_with_api]:
                try:
                    results = method(search_query, max_results)
                    if results:
                        return results
                except Exception as e:
                    self.logger.debug(f"Search with term '{term}' failed: {e}")
        
        raise SearchError(f"Failed to search Bilibili for: {query}")
    
    def _search_with_ytdlp(self, query: str, max_results: int) -> List[VideoInfo]:
        """Search using yt-dlp."""
        self.logger.info(f"Searching Bilibili with yt-dlp for: {query}")
        
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,
            'force_generic_extractor': False,
            'default_search': 'bilisearch',
            'playlistend': max_results,
            'nocheckcertificate': True,  # Skip SSL verification
        }
        
        video_list = []
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            search_results = ydl.extract_info(
                f"bilisearch{max_results}:{query}", 
                download=False
            )
            
            if search_results and 'entries' in search_results:
                for entry in search_results['entries'][:max_results]:
                    if entry:
                        info = VideoInfo(
                            id=entry.get('id', 'unknown'),
                            title=entry.get('title', 'Unknown'),
                            url=entry.get('url', '') or f"https://www.bilibili.com/video/{entry.get('id', '')}",
                            channel=entry.get('uploader', 'Unknown'),
                            platform=self.name,
                            duration=self._format_duration(entry.get('duration', 0)),
                            views=str(entry.get('view_count', 'Unknown'))
                        )
                        video_list.append(info)
                        self.logger.debug(f"Found video: {info}")
        
        self.logger.info(f"Found {len(video_list)} videos on Bilibili")
        return video_list
    
    def _search_with_api(self, query: str, max_results: int) -> List[VideoInfo]:
        """Search using Bilibili API."""
        self.logger.info(f"Searching Bilibili API for: {query}")
        
        encoded_query = quote(query)
        search_url = f"https://api.bilibili.com/x/web-interface/search/type"
        
        params = {
            'search_type': 'video',
            'keyword': encoded_query,
            'page': 1,
            'page_size': max_results
        }
        
        headers = self._get_api_headers()
        
        try:
            # Create custom session with SSL workaround
            session = requests.Session()
            session.verify = False  # Disable SSL verification for Bilibili
            
            response = session.get(search_url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('code') != 0:
                raise SearchError(f"API error: {data.get('message', 'Unknown error')}")
            
            video_list = []
            results = data.get('data', {}).get('result', [])
            
            for video in results[:max_results]:
                bvid = video.get('bvid', '')
                info = VideoInfo(
                    id=bvid,
                    title=self._clean_html(video.get('title', '')),
                    url=f"https://www.bilibili.com/video/{bvid}",
                    channel=video.get('author', 'Unknown'),
                    platform=self.name,
                    duration=video.get('duration', 'Unknown'),
                    views=str(video.get('play', 0))
                )
                video_list.append(info)
                self.logger.debug(f"Found video: {info}")
            
            return video_list
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"API request failed: {e}")
            return []
    
    def download_audio(self, video_info: VideoInfo, output_dir: Path) -> Optional[Path]:
        """
        Download audio from Bilibili video.
        
        Args:
            video_info: Video information
            output_dir: Directory to save audio
            
        Returns:
            Path to downloaded audio file
            
        Raises:
            DownloadError: If download fails
        """
        output_path = output_dir / f"{video_info.id}.mp3"
        
        # Check if already exists
        if output_path.exists():
            self.logger.info(f"Audio already exists: {output_path}")
            return output_path
        
        # Try multiple download methods
        methods = [
            self._download_with_ytdlp,
            self._download_with_ytdlp_subprocess,
            self._download_with_streamlink
        ]
        
        for method in methods:
            try:
                self.logger.info(f"Trying download method: {method.__name__}")
                result = method(video_info, output_dir)
                if result and result.exists():
                    return result
            except Exception as e:
                self.logger.warning(f"Download method {method.__name__} failed: {e}")
        
        # If all methods fail, provide helpful error message
        raise DownloadError(
            f"Failed to download from Bilibili. This may be due to:\n"
            f"1. SSL/network issues with Bilibili\n"
            f"2. Video requires login (save bilibili_cookies.txt)\n"
            f"3. Region restrictions\n"
            f"Try manually downloading and place as: {output_path}"
        )
    
    def _download_with_ytdlp(self, video_info: VideoInfo, output_dir: Path) -> Optional[Path]:
        """Download using yt-dlp Python API."""
        output_path = output_dir / f"{video_info.id}.mp3"
        
        # Prepare download options with SSL workarounds
        ydl_opts = self.get_download_options()
        ydl_opts.update({
            'outtmpl': str(output_dir / f"{video_info.id}.%(ext)s"),
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'referer': 'https://www.bilibili.com/',
            'nocheckcertificate': True,  # Skip SSL verification
            'geo_bypass': True,  # Try to bypass geo restrictions
            'geo_bypass_country': 'CN',  # Bypass as if from China
            # Add retries
            'retries': 3,
            'fragment_retries': 3,
        })
        
        self.logger.info(f"Downloading audio from: {video_info.url}")
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([video_info.url])
        
        if output_path.exists():
            self.logger.info(f"Audio downloaded successfully: {output_path}")
            return output_path
        
        return None
    
    def _download_with_ytdlp_subprocess(self, video_info: VideoInfo, output_dir: Path) -> Optional[Path]:
        """Download using yt-dlp command line (sometimes more reliable)."""
        output_path = output_dir / f"{video_info.id}.mp3"
        
        cmd = [
            'yt-dlp',
            '--no-check-certificate',  # Skip SSL verification
            '--extract-audio',
            '--audio-format', 'mp3',
            '--audio-quality', '192K',
            '--output', str(output_dir / f"{video_info.id}.%(ext)s"),
            '--user-agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            '--referer', 'https://www.bilibili.com/',
            '--geo-bypass',
            '--geo-bypass-country', 'CN',
            '--retries', '3',
            video_info.url
        ]
        
        # Add cookies if available
        cookies_file = self.get_cookies_file()
        if cookies_file:
            cmd.extend(['--cookies', str(cookies_file)])
        
        self.logger.info(f"Running command: {' '.join(cmd)}")
        
        try:
            # Set environment to avoid SSL issues
            env = os.environ.copy()
            env['PYTHONHTTPSVERIFY'] = '0'
            
            result = subprocess.run(cmd, capture_output=True, text=True, env=env)
            
            if result.returncode == 0 and output_path.exists():
                self.logger.info("Download successful via subprocess")
                return output_path
            else:
                self.logger.error(f"Subprocess error: {result.stderr}")
                return None
                
        except Exception as e:
            self.logger.error(f"Subprocess download error: {e}")
            return None
    
    def _download_with_streamlink(self, video_info: VideoInfo, output_dir: Path) -> Optional[Path]:
        """Try downloading with streamlink as fallback."""
        output_path = output_dir / f"{video_info.id}.mp3"
        temp_path = output_dir / f"{video_info.id}_temp.ts"
        
        try:
            # Check if streamlink is available
            subprocess.run(['streamlink', '--version'], capture_output=True, check=True)
            
            cmd = [
                'streamlink',
                '--http-no-ssl-verify',  # Skip SSL verification
                '--player-passthrough', 'hls',
                video_info.url,
                'best',
                '-o', str(temp_path)
            ]
            
            self.logger.info("Trying streamlink download...")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0 and temp_path.exists():
                # Convert to MP3
                convert_cmd = [
                    'ffmpeg',
                    '-i', str(temp_path),
                    '-acodec', 'mp3',
                    '-ab', '192k',
                    str(output_path),
                    '-y'
                ]
                
                subprocess.run(convert_cmd, capture_output=True, check=True)
                
                # Clean up temp file
                if temp_path.exists():
                    temp_path.unlink()
                
                if output_path.exists():
                    self.logger.info("Download successful via streamlink")
                    return output_path
                    
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.logger.debug("Streamlink not available or failed")
        
        return None
    
    def _get_api_headers(self) -> Dict[str, str]:
        """Get headers for API requests."""
        return {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://search.bilibili.com/',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7',
            'Origin': 'https://search.bilibili.com',
            'Cookie': 'buvid3=1; b_nut=1; i-wanna-go-back=-1; _uuid=1; CURRENT_FNVAL=4048; rpdid=1'
        }
    
    def _format_duration(self, seconds: int) -> str:
        """Format duration from seconds to readable format."""
        if not seconds:
            return 'Unknown'
        
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        
        if hours > 0:
            return f"{hours}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes}:{secs:02d}"
    
    def _clean_html(self, text: str) -> str:
        """Remove HTML tags from text."""
        import re
        return re.sub(r'<[^>]+>', '', text)