import yt_dlp
import os
import logging
from alternative_downloader import try_alternative_download, download_with_cookies_instructions

logger = logging.getLogger(__name__)

def download_audio(video_url, video_id, output_dir='audio'):
    """
    Download audio from a YouTube video.
    
    Args:
        video_url (str): YouTube video URL
        video_id (str): Video ID for naming the file
        output_dir (str): Directory to save audio files
        
    Returns:
        str: Path to the downloaded audio file, or None if failed
    """
    try:
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        output_path = os.path.join(output_dir, f"{video_id}.mp3")
        
        # Check if file already exists
        if os.path.exists(output_path):
            logger.info(f"Audio file already exists: {output_path}")
            return output_path
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(output_dir, f"{video_id}.%(ext)s"),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'quiet': True,
            'no_warnings': True,
            'no_check_certificate': True,
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'referer': 'https://www.youtube.com/',
            'cookiefile': 'youtube_cookies.txt' if os.path.exists('youtube_cookies.txt') else None,
            'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            logger.info(f"Downloading audio from: {video_url}")
            ydl.download([video_url])
            
        logger.info(f"Audio downloaded successfully: {output_path}")
        return output_path
        
    except Exception as e:
        logger.error(f"Error downloading audio from {video_url}: {str(e)}")
        
        # Try alternative download method
        logger.info("Trying alternative download method...")
        result = try_alternative_download(video_url, video_id, output_dir)
        
        if result:
            return result
        else:
            # Provide instructions for manual resolution
            logger.error("\n" + download_with_cookies_instructions())
            return None