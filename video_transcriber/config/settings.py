"""Configuration settings for the video transcriber."""

import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


@dataclass
class Settings:
    """Application settings with sensible defaults."""
    
    # API Configuration
    openai_api_key: Optional[str] = field(default_factory=lambda: os.getenv("OPENAI_API_KEY"))
    openai_model: str = "gpt-4o-mini"
    whisper_model: str = "whisper-1"
    
    # Directory Configuration
    base_dir: Path = field(default_factory=lambda: Path.cwd())
    audio_dir: Path = field(default_factory=lambda: Path("audio"))
    transcript_dir: Path = field(default_factory=lambda: Path("transcripts"))
    summary_dir: Path = field(default_factory=lambda: Path("summaries"))
    
    # Processing Configuration
    max_videos: int = 3
    audio_quality: str = "192"
    max_file_size_mb: int = 25
    
    # Platform Configuration
    youtube_cookies_file: str = "youtube_cookies.txt"
    bilibili_cookies_file: str = "bilibili_cookies.txt"
    
    # Logging Configuration
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    def __post_init__(self):
        """Create directories if they don't exist."""
        for dir_attr in ["audio_dir", "transcript_dir", "summary_dir"]:
            dir_path = getattr(self, dir_attr)
            if not dir_path.is_absolute():
                dir_path = self.base_dir / dir_path
                setattr(self, dir_attr, dir_path)
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def validate(self) -> None:
        """Validate settings and raise exceptions for invalid configurations."""
        if not self.openai_api_key:
            raise ValueError(
                "OpenAI API key not provided. "
                "Set OPENAI_API_KEY environment variable or pass --api-key"
            )
        
        if self.max_videos < 1:
            raise ValueError("max_videos must be at least 1")
        
        if self.max_file_size_mb < 1:
            raise ValueError("max_file_size_mb must be at least 1")


# Global settings instance
settings = Settings()