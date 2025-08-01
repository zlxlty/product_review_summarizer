"""File management utilities."""

from pathlib import Path
from typing import Dict, Any
import json


class FileManager:
    """Handles file operations for the transcriber."""
    
    def __init__(self, base_dir: Path = Path.cwd()):
        """
        Initialize FileManager.
        
        Args:
            base_dir: Base directory for file operations
        """
        self.base_dir = base_dir
    
    def save_text(
        self, 
        content: str, 
        filename: str, 
        directory: Path,
        metadata: Dict[str, Any] = None
    ) -> Path:
        """
        Save text content to a file.
        
        Args:
            content: Text content to save
            filename: Name of the file
            directory: Directory to save in
            metadata: Optional metadata to include
            
        Returns:
            Path to saved file
        """
        # Ensure directory exists
        directory.mkdir(parents=True, exist_ok=True)
        
        # Build full content with metadata
        if metadata:
            header = self._format_metadata(metadata)
            full_content = f"{header}\n{'='*80}\n\n{content}"
        else:
            full_content = content
        
        # Save file
        filepath = directory / filename
        filepath.write_text(full_content, encoding='utf-8')
        
        return filepath
    
    def save_json(self, data: Dict[str, Any], filepath: Path) -> Path:
        """
        Save data as JSON.
        
        Args:
            data: Data to save
            filepath: Path to save to
            
        Returns:
            Path to saved file
        """
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def load_json(self, filepath: Path) -> Dict[str, Any]:
        """
        Load JSON data from file.
        
        Args:
            filepath: Path to JSON file
            
        Returns:
            Loaded data
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _format_metadata(self, metadata: Dict[str, Any]) -> str:
        """
        Format metadata as a header string.
        
        Args:
            metadata: Metadata dictionary
            
        Returns:
            Formatted header string
        """
        lines = []
        for key, value in metadata.items():
            # Convert key from snake_case to Title Case
            formatted_key = key.replace('_', ' ').title()
            lines.append(f"{formatted_key}: {value}")
        
        return '\n'.join(lines)
    
    @staticmethod
    def generate_filename(video_id: str, suffix: str) -> str:
        """
        Generate a standardized filename.
        
        Args:
            video_id: Video identifier
            suffix: File suffix (e.g., 'transcript', 'summary')
            
        Returns:
            Generated filename
        """
        return f"{video_id}_{suffix}.txt"
    
    @staticmethod
    def check_file_size(filepath: Path, max_size_mb: float) -> bool:
        """
        Check if file size is within limit.
        
        Args:
            filepath: Path to file
            max_size_mb: Maximum size in MB
            
        Returns:
            True if file is within size limit
        """
        if not filepath.exists():
            return False
        
        size_mb = filepath.stat().st_size / (1024 * 1024)
        return size_mb <= max_size_mb