import logging
import subprocess
import os

logger = logging.getLogger(__name__)

def download_with_cookies_instructions():
    """
    Provide instructions for downloading with cookies when YouTube blocks access.
    """
    instructions = """
    YouTube is blocking automated downloads. Here are solutions:

    OPTION 1: Use YouTube cookies (Recommended)
    1. Install a browser extension like "Get cookies.txt"
    2. Log into YouTube in your browser
    3. Export cookies to 'youtube_cookies.txt' in this directory
    4. Run the program again

    OPTION 2: Use alternative YouTube instances
    You can modify the video URLs to use alternative instances like:
    - Replace 'youtube.com' with 'yewtu.be'
    - Replace 'youtube.com' with 'invidious.io'

    OPTION 3: Manual download
    1. Download the videos manually using browser extensions
    2. Convert to MP3 using online converters
    3. Place the MP3 files in the 'audio' directory with the video ID as filename
    4. The program will skip download and proceed with transcription
    """
    return instructions

def try_alternative_download(video_url, video_id, output_dir='audio'):
    """
    Try alternative download methods when main method fails.
    """
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, f"{video_id}.mp3")
    
    # Try using youtube-dl command directly
    try:
        logger.info("Trying alternative download method...")
        cmd = [
            'yt-dlp',
            '--extract-audio',
            '--audio-format', 'mp3',
            '--audio-quality', '192K',
            '--output', os.path.join(output_dir, f"{video_id}.%(ext)s"),
            '--user-agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            '--add-header', 'Accept-Language:en-US,en;q=0.9',
            '--no-check-certificate',
            video_url
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0 and os.path.exists(output_path):
            logger.info("Alternative download successful!")
            return output_path
        else:
            logger.error(f"Alternative download failed: {result.stderr}")
            return None
            
    except Exception as e:
        logger.error(f"Alternative download error: {str(e)}")
        return None