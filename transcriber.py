import os
import logging
from openai import OpenAI
from pydub import AudioSegment
from pydub.utils import which

logger = logging.getLogger(__name__)

# Check for ffmpeg
AudioSegment.converter = which("ffmpeg")

def transcribe_audio(audio_path, api_key):
    """
    Transcribe audio using OpenAI's Whisper API.
    
    Args:
        audio_path (str): Path to the audio file
        api_key (str): OpenAI API key
        
    Returns:
        str: Transcribed text, or None if failed
    """
    try:
        client = OpenAI(api_key=api_key)
        
        # Check file size (OpenAI has a 25MB limit)
        file_size = os.path.getsize(audio_path) / (1024 * 1024)  # Size in MB
        
        if file_size > 25:
            logger.warning(f"Audio file is {file_size:.2f}MB, which exceeds OpenAI's 25MB limit")
            # Could implement audio splitting here if needed
            return None
        
        logger.info(f"Transcribing audio file: {audio_path}")
        
        with open(audio_path, "rb") as audio_file:
            response = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text"
            )
        
        logger.info("Transcription completed successfully")
        return response
        
    except Exception as e:
        logger.error(f"Error transcribing audio: {str(e)}")
        return None