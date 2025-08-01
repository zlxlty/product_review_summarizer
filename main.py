#!/usr/bin/env python3
"""
Video Review Transcriber CLI

A command-line tool for downloading, transcribing, and summarizing product review videos
from YouTube and Bilibili.
"""

import argparse
import sys
from typing import List

from video_transcriber import VideoTranscriber
from video_transcriber.config import Settings
from video_transcriber.exceptions import VideoTranscriberError


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Download and transcribe product review videos from YouTube or Bilibili",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "iPhone 15 Pro"                    # Search YouTube (default)
  %(prog)s "MacBook Pro" --platform bilibili  # Search Bilibili
  %(prog)s "AirPods" --platform both          # Search both platforms
  %(prog)s "Sony WH-1000XM5" --max-videos 5   # Process 5 videos per platform
        """
    )
    
    parser.add_argument(
        "product",
        type=str,
        help="Name of the product to search reviews for"
    )
    
    parser.add_argument(
        "--platform",
        type=str,
        choices=["youtube", "bilibili", "both"],
        default="youtube",
        help="Platform to search on (default: youtube)"
    )
    
    parser.add_argument(
        "--max-videos",
        type=int,
        default=None,
        help="Maximum number of videos to process per platform (default: 3)"
    )
    
    parser.add_argument(
        "--api-key",
        type=str,
        help="OpenAI API key (can also be set via OPENAI_API_KEY env variable)"
    )
    
    parser.add_argument(
        "--log-level",
        type=str,
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level (default: INFO)"
    )
    
    parser.add_argument(
        "--audio-dir",
        type=str,
        help="Directory to save audio files (default: ./audio)"
    )
    
    parser.add_argument(
        "--transcript-dir",
        type=str,
        help="Directory to save transcripts (default: ./transcripts)"
    )
    
    parser.add_argument(
        "--summary-dir",
        type=str,
        help="Directory to save summaries (default: ./summaries)"
    )
    
    return parser.parse_args()


def get_platforms(platform_arg: str) -> List[str]:
    """Convert platform argument to list of platforms."""
    if platform_arg == "both":
        return ["youtube", "bilibili"]
    return [platform_arg]


def main() -> int:
    """Main entry point."""
    args = parse_arguments()
    
    try:
        # Create settings with command-line overrides
        settings = Settings()
        
        # Override settings from command line
        if args.api_key:
            settings.openai_api_key = args.api_key
        if args.log_level:
            settings.log_level = args.log_level
        if args.audio_dir:
            settings.audio_dir = settings.base_dir / args.audio_dir
        if args.transcript_dir:
            settings.transcript_dir = settings.base_dir / args.transcript_dir
        if args.summary_dir:
            settings.summary_dir = settings.base_dir / args.summary_dir
        if args.max_videos:
            settings.max_videos = args.max_videos
        
        # Create transcriber
        transcriber = VideoTranscriber(settings)
        
        # Get platforms
        platforms = get_platforms(args.platform)
        
        # Run transcription
        results = transcriber.run(
            product_name=args.product,
            platforms=platforms,
            max_videos=args.max_videos
        )
        
        # Return success if at least one video was processed
        if results['total_processed'] > 0:
            return 0
        else:
            print("\nNo videos were successfully processed.", file=sys.stderr)
            return 1
            
    except VideoTranscriberError as e:
        print(f"\nError: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"\nUnexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())