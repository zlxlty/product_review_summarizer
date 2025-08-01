"""Video processing functionality."""

from pathlib import Path
from typing import Optional, Dict, Any
import logging
from datetime import datetime

from openai import OpenAI

from ..platforms.base import VideoInfo
from ..exceptions import TranscriptionError, SummarizationError
from ..utils.file_manager import FileManager
from ..config.settings import Settings


class VideoProcessor:
    """Handles transcription and summarization of videos."""
    
    def __init__(self, settings: Settings, logger: Optional[logging.Logger] = None):
        """
        Initialize VideoProcessor.
        
        Args:
            settings: Application settings
            logger: Logger instance
        """
        self.settings = settings
        self.logger = logger or logging.getLogger(self.__class__.__name__)
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.file_manager = FileManager(settings.base_dir)
    
    def process_video(self, video_info: VideoInfo, audio_path: Path) -> Dict[str, Path]:
        """
        Process a video: transcribe and summarize.
        
        Args:
            video_info: Video information
            audio_path: Path to audio file
            
        Returns:
            Dictionary with paths to transcript and summary files
            
        Raises:
            TranscriptionError: If transcription fails
            SummarizationError: If summarization fails
        """
        self.logger.info(f"Processing video: {video_info.title}")
        
        # Transcribe audio
        transcript = self._transcribe_audio(audio_path)
        
        # Save transcript
        transcript_path = self._save_transcript(video_info, transcript)
        
        # Generate summary
        summary = self._generate_summary(video_info, transcript)
        
        # Save summary
        summary_path = self._save_summary(video_info, summary)
        
        return {
            'transcript': transcript_path,
            'summary': summary_path
        }
    
    def _transcribe_audio(self, audio_path: Path) -> str:
        """
        Transcribe audio using OpenAI Whisper.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Transcribed text
            
        Raises:
            TranscriptionError: If transcription fails
        """
        try:
            # Check file size
            if not self.file_manager.check_file_size(audio_path, self.settings.max_file_size_mb):
                raise TranscriptionError(
                    f"Audio file exceeds {self.settings.max_file_size_mb}MB limit"
                )
            
            self.logger.info(f"Transcribing audio: {audio_path}")
            
            with open(audio_path, "rb") as audio_file:
                response = self.client.audio.transcriptions.create(
                    model=self.settings.whisper_model,
                    file=audio_file,
                    response_format="text"
                )
            
            self.logger.info("Transcription completed successfully")
            return response
            
        except Exception as e:
            self.logger.error(f"Transcription error: {e}")
            raise TranscriptionError(f"Failed to transcribe audio: {e}") from e
    
    def _generate_summary(self, video_info: VideoInfo, transcript: str) -> str:
        """
        Generate summary using OpenAI GPT.
        
        Args:
            video_info: Video information
            transcript: Transcribed text
            
        Returns:
            Summary text
            
        Raises:
            SummarizationError: If summarization fails
        """
        try:
            prompt = self._build_summary_prompt(video_info.title, transcript)
            
            self.logger.info(f"Generating summary for: {video_info.title}")
            
            response = self.client.chat.completions.create(
                model=self.settings.openai_model,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are an expert at summarizing product reviews."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            summary = response.choices[0].message.content
            self.logger.info("Summary generated successfully")
            return summary
            
        except Exception as e:
            self.logger.error(f"Summarization error: {e}")
            raise SummarizationError(f"Failed to generate summary: {e}") from e
    
    def _build_summary_prompt(self, video_title: str, transcript: str) -> str:
        """Build the prompt for summarization."""
        return f"""You are a helpful assistant that creates concise summaries of product review videos.
        
Video Title: {video_title}

Please provide a comprehensive summary of the following product review transcript. Include:
1. Main product features discussed
2. Pros and cons mentioned
3. Overall reviewer sentiment and recommendation
4. Key insights or notable points
5. Any comparisons with other products

Transcript:
{transcript}

Summary:"""
    
    def _save_transcript(self, video_info: VideoInfo, transcript: str) -> Path:
        """Save transcript to file."""
        metadata = self._build_metadata(video_info)
        filename = self.file_manager.generate_filename(video_info.id, "transcript")
        
        content = f"TRANSCRIPT:\n\n{transcript}"
        
        return self.file_manager.save_text(
            content,
            filename,
            self.settings.transcript_dir,
            metadata
        )
    
    def _save_summary(self, video_info: VideoInfo, summary: str) -> Path:
        """Save summary to file."""
        metadata = self._build_metadata(video_info)
        filename = self.file_manager.generate_filename(video_info.id, "summary")
        
        content = f"SUMMARY:\n\n{summary}"
        
        return self.file_manager.save_text(
            content,
            filename,
            self.settings.summary_dir,
            metadata
        )
    
    def _build_metadata(self, video_info: VideoInfo) -> Dict[str, Any]:
        """Build metadata dictionary for file headers."""
        return {
            "video_title": video_info.title,
            "platform": video_info.platform.capitalize(),
            "channel": video_info.channel,
            "url": video_info.url,
            "date_processed": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }