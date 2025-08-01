"""Main transcriber class that orchestrates the entire process."""

from typing import List, Dict, Any, Optional

from ..platforms import Platform, YouTubePlatform, BilibiliPlatform
from ..config.settings import Settings
from ..utils.logger import setup_logger
from .processor import VideoProcessor
from ..exceptions import VideoTranscriberError


class VideoTranscriber:
    """Main class that orchestrates video transcription and summarization."""
    
    def __init__(self, settings: Optional[Settings] = None):
        """
        Initialize VideoTranscriber.
        
        Args:
            settings: Application settings (uses defaults if None)
        """
        self.settings = settings or Settings()
        self.logger = setup_logger(
            "video_transcriber",
            self.settings.log_level,
            format_string=self.settings.log_format
        )
        
        # Initialize platforms
        self.platforms: Dict[str, Platform] = {
            'youtube': YouTubePlatform(),
            'bilibili': BilibiliPlatform()
        }
        
        # Initialize processor
        self.processor = VideoProcessor(self.settings, self.logger)
    
    def run(
        self,
        product_name: str,
        platforms: List[str] = None,
        max_videos: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Run the transcription process.
        
        Args:
            product_name: Product to search for
            platforms: List of platforms to search (defaults to all)
            max_videos: Maximum videos per platform (uses settings default if None)
            
        Returns:
            Dictionary with results and statistics
        """
        # Validate settings
        self.settings.validate()
        
        # Set defaults
        if platforms is None:
            platforms = list(self.platforms.keys())
        if max_videos is None:
            max_videos = self.settings.max_videos
        
        self.logger.info(f"Starting transcription for: {product_name}")
        self.logger.info(f"Platforms: {platforms}, Max videos: {max_videos}")
        
        results = {
            'product': product_name,
            'platforms': {},
            'total_processed': 0,
            'total_failed': 0
        }
        
        # Process each platform
        for platform_name in platforms:
            if platform_name not in self.platforms:
                self.logger.warning(f"Unknown platform: {platform_name}")
                continue
            
            platform_results = self._process_platform(
                self.platforms[platform_name],
                product_name,
                max_videos
            )
            
            results['platforms'][platform_name] = platform_results
            results['total_processed'] += platform_results['processed']
            results['total_failed'] += platform_results['failed']
        
        # Log summary
        self._log_summary(results)
        
        return results
    
    def _process_platform(
        self,
        platform: Platform,
        product_name: str,
        max_videos: int
    ) -> Dict[str, Any]:
        """Process videos from a single platform."""
        platform_results = {
            'videos': [],
            'processed': 0,
            'failed': 0
        }
        
        try:
            # Search for videos
            self.logger.info(f"Searching {platform.name} for {product_name}...")
            videos = platform.search(product_name, max_videos)
            
            if not videos:
                self.logger.warning(f"No videos found on {platform.name}")
                return platform_results
            
            self.logger.info(f"Found {len(videos)} videos on {platform.name}")
            
            # Process each video
            for i, video_info in enumerate(videos, 1):
                self.logger.info(f"\nProcessing video {i}/{len(videos)}: {video_info.title}")
                
                video_result = {
                    'video': video_info,
                    'status': 'failed',
                    'audio_path': None,
                    'transcript_path': None,
                    'summary_path': None,
                    'error': None
                }
                
                try:
                    # Download audio
                    audio_path = platform.download_audio(
                        video_info,
                        self.settings.audio_dir
                    )
                    
                    if not audio_path:
                        raise VideoTranscriberError("Failed to download audio")
                    
                    video_result['audio_path'] = str(audio_path)
                    
                    # Process video
                    process_results = self.processor.process_video(video_info, audio_path)
                    
                    video_result.update({
                        'status': 'success',
                        'transcript_path': str(process_results['transcript']),
                        'summary_path': str(process_results['summary'])
                    })
                    
                    platform_results['processed'] += 1
                    
                except Exception as e:
                    self.logger.error(f"Failed to process video: {e}")
                    video_result['error'] = str(e)
                    platform_results['failed'] += 1
                
                platform_results['videos'].append(video_result)
                
        except Exception as e:
            self.logger.error(f"Platform error for {platform.name}: {e}")
            platform_results['error'] = str(e)
        
        return platform_results
    
    def _log_summary(self, results: Dict[str, Any]) -> None:
        """Log a summary of the processing results."""
        self.logger.info("\n" + "="*80)
        self.logger.info("Processing Complete!")
        self.logger.info(f"Product: {results['product']}")
        self.logger.info(f"Total processed: {results['total_processed']}")
        self.logger.info(f"Total failed: {results['total_failed']}")
        
        for platform, platform_results in results['platforms'].items():
            self.logger.info(
                f"{platform.capitalize()}: "
                f"{platform_results['processed']} processed, "
                f"{platform_results['failed']} failed"
            )
        
        self.logger.info(f"Audio files saved in: {self.settings.audio_dir}")
        self.logger.info(f"Transcripts saved in: {self.settings.transcript_dir}")
        self.logger.info(f"Summaries saved in: {self.settings.summary_dir}")