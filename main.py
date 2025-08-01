#!/usr/bin/env python3
import os
import logging
import argparse
from datetime import datetime
from dotenv import load_dotenv

from youtube_search import search_youtube_reviews
from audio_downloader import download_audio
from transcriber import transcribe_audio
from summarizer import summarize_transcript

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def create_output_directories():
    """Create necessary output directories."""
    directories = ['audio', 'transcripts', 'summaries']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

def save_text_file(content, filename, directory):
    """Save text content to a file."""
    filepath = os.path.join(directory, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    return filepath

def process_video(video_info, api_key):
    """Process a single video: download, transcribe, and summarize."""
    video_id = video_info['id']
    video_title = video_info['title']
    video_url = video_info['url']
    
    logger.info(f"\nProcessing: {video_title}")
    logger.info(f"Channel: {video_info['channel']}")
    logger.info(f"Views: {video_info['views']}")
    
    # Step 1: Download audio
    audio_path = download_audio(video_url, video_id)
    if not audio_path:
        logger.error(f"Failed to download audio for video: {video_title}")
        return False
    
    # Step 2: Transcribe audio
    transcript = transcribe_audio(audio_path, api_key)
    if not transcript:
        logger.error(f"Failed to transcribe audio for video: {video_title}")
        return False
    
    # Save transcript
    transcript_filename = f"{video_id}_transcript.txt"
    transcript_path = save_text_file(
        f"Video Title: {video_title}\n"
        f"Channel: {video_info['channel']}\n"
        f"URL: {video_url}\n"
        f"Date Processed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"\n{'='*80}\n\n"
        f"TRANSCRIPT:\n\n{transcript}",
        transcript_filename,
        'transcripts'
    )
    logger.info(f"Transcript saved to: {transcript_path}")
    
    # Step 3: Generate summary
    summary = summarize_transcript(transcript, video_title, api_key)
    if not summary:
        logger.error(f"Failed to generate summary for video: {video_title}")
        return False
    
    # Save summary
    summary_filename = f"{video_id}_summary.txt"
    summary_path = save_text_file(
        f"Video Title: {video_title}\n"
        f"Channel: {video_info['channel']}\n"
        f"URL: {video_url}\n"
        f"Date Processed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"\n{'='*80}\n\n"
        f"SUMMARY:\n\n{summary}",
        summary_filename,
        'summaries'
    )
    logger.info(f"Summary saved to: {summary_path}")
    
    return True

def main():
    parser = argparse.ArgumentParser(
        description='Download and transcribe YouTube product review videos'
    )
    parser.add_argument(
        'product',
        type=str,
        help='Name of the product to search reviews for'
    )
    parser.add_argument(
        '--max-videos',
        type=int,
        default=3,
        help='Maximum number of videos to process (default: 3)'
    )
    parser.add_argument(
        '--api-key',
        type=str,
        help='OpenAI API key (can also be set via OPENAI_API_KEY env variable)'
    )
    
    args = parser.parse_args()
    
    # Get API key
    api_key = args.api_key or os.getenv('OPENAI_API_KEY')
    if not api_key:
        logger.error("OpenAI API key not provided. Set OPENAI_API_KEY environment variable or use --api-key")
        return 1
    
    # Create output directories
    create_output_directories()
    
    # Search for videos
    logger.info(f"Searching for {args.product} review videos...")
    videos = search_youtube_reviews(args.product, max_results=args.max_videos)
    
    if not videos:
        logger.error("No videos found")
        return 1
    
    logger.info(f"Found {len(videos)} videos")
    
    # Process each video
    successful = 0
    for i, video in enumerate(videos, 1):
        logger.info(f"\n{'='*80}")
        logger.info(f"Processing video {i}/{len(videos)}")
        
        if process_video(video, api_key):
            successful += 1
        else:
            logger.warning(f"Failed to process video: {video['title']}")
    
    # Final report
    logger.info(f"\n{'='*80}")
    logger.info(f"Processing complete!")
    logger.info(f"Successfully processed {successful}/{len(videos)} videos")
    logger.info(f"Audio files saved in: ./audio/")
    logger.info(f"Transcripts saved in: ./transcripts/")
    logger.info(f"Summaries saved in: ./summaries/")
    
    return 0

if __name__ == "__main__":
    exit(main())