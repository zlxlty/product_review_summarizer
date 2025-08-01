# Video Review Transcriber

A professional Python tool for downloading, transcribing, and summarizing product review videos from YouTube and Bilibili. Built with a modular, extensible architecture following industry best practices.

## Features

- 🎥 **Multi-platform Support**: Search and process videos from YouTube and Bilibili
- 🎯 **Smart Search**: Automatically tries multiple search terms and fallback methods
- 🎙️ **Audio Transcription**: Uses OpenAI's Whisper API for accurate transcription
- 📝 **AI Summarization**: Generates concise summaries using GPT models
- 🏗️ **Modular Architecture**: Clean, extensible codebase with proper separation of concerns
- 🔧 **Configurable**: Flexible configuration through environment variables and command-line arguments
- 📊 **Comprehensive Logging**: Detailed logging for debugging and monitoring
- 🛡️ **Error Handling**: Robust error handling with graceful fallbacks

## Architecture

The project follows a modular architecture with clear separation of concerns:

```
video_transcriber/
├── platforms/          # Platform-specific implementations
│   ├── base.py        # Abstract base classes
│   ├── youtube.py     # YouTube implementation
│   └── bilibili.py    # Bilibili implementation
├── core/              # Core processing logic
│   ├── transcriber.py # Main orchestrator
│   └── processor.py   # Video processing
├── config/            # Configuration management
│   └── settings.py    # Settings and validation
├── utils/             # Utility functions
│   ├── logger.py      # Logging utilities
│   └── file_manager.py # File operations
└── exceptions.py      # Custom exceptions
```

## Installation

### Prerequisites

- Python 3.8 or higher
- FFmpeg installed on your system
- OpenAI API key

### Install FFmpeg

```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt-get install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
```

### Install Package

```bash
# Clone the repository
git clone https://github.com/yourusername/video-transcriber.git
cd video-transcriber

# Install in development mode
pip install -e .

# Or install directly
pip install .
```

### Configuration

1. Create a `.env` file in your project root:
```env
OPENAI_API_KEY=your_actual_api_key_here
```

2. Or export as environment variable:
```bash
export OPENAI_API_KEY=your_actual_api_key_here
```

## Usage

### Basic Usage

```bash
# Search YouTube (default)
python main.py "iPhone 15 Pro"

# Search Bilibili
python main.py "iPhone 15 Pro" --platform bilibili

# Search both platforms
python main.py "MacBook Pro" --platform both
```

### Advanced Options

```bash
# Process more videos
python main.py "Sony WH-1000XM5" --max-videos 5

# Custom directories
python main.py "AirPods" --audio-dir downloads/audio --transcript-dir output/transcripts

# Debug mode
python main.py "Tesla Model 3" --log-level DEBUG

# Specify API key via command line (not recommended)
python main.py "Samsung Galaxy" --api-key your_key_here
```

### Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `product` | Product name to search for | Required |
| `--platform` | Platform to search: youtube, bilibili, both | youtube |
| `--max-videos` | Maximum videos per platform | 3 |
| `--api-key` | OpenAI API key | From env |
| `--log-level` | Logging level: DEBUG, INFO, WARNING, ERROR | INFO |
| `--audio-dir` | Directory for audio files | ./audio |
| `--transcript-dir` | Directory for transcripts | ./transcripts |
| `--summary-dir` | Directory for summaries | ./summaries |

## Output Structure

The tool creates three directories:

```
audio/
├── VIDEO_ID_1.mp3
├── VIDEO_ID_2.mp3
└── ...

transcripts/
├── VIDEO_ID_1_transcript.txt
├── VIDEO_ID_2_transcript.txt
└── ...

summaries/
├── VIDEO_ID_1_summary.txt
├── VIDEO_ID_2_summary.txt
└── ...
```

Each transcript and summary file includes:
- Video title
- Platform
- Channel name
- Video URL
- Processing timestamp
- Content (transcript or summary)

## API Usage

You can also use the package programmatically:

```python
from video_transcriber import VideoTranscriber
from video_transcriber.config import Settings

# Configure settings
settings = Settings(
    openai_api_key="your_api_key",
    max_videos=5,
    log_level="INFO"
)

# Create transcriber
transcriber = VideoTranscriber(settings)

# Run transcription
results = transcriber.run(
    product_name="iPhone 15 Pro",
    platforms=["youtube", "bilibili"],
    max_videos=3
)

# Process results
print(f"Processed {results['total_processed']} videos")
print(f"Failed {results['total_failed']} videos")
```

## Platform-Specific Notes

### YouTube
- May require cookies for some videos
- Save cookies as `youtube_cookies.txt` in the project root
- Supports automatic fallback download methods

### Bilibili
- Automatically tries multiple search terms (English and Chinese)
- Supports both API and yt-dlp search methods
- Some videos may require cookies (`bilibili_cookies.txt`)

## Troubleshooting

### Common Issues

1. **FFmpeg not found**
   - Ensure FFmpeg is installed and in your PATH
   - Test with: `ffmpeg -version`

2. **API key errors**
   - Verify your OpenAI API key is valid
   - Check you have sufficient credits

3. **Download failures**
   - Export cookies from your browser
   - Try using `--platform both` to search multiple platforms
   - Some videos may be region-restricted

4. **Large file errors**
   - Videos over 25MB (audio) may fail
   - The tool will skip these automatically

### Cookie Export

For restricted videos, export cookies:

1. Install browser extension: "Get cookies.txt"
2. Log into the platform
3. Export cookies while on the site
4. Save as `platform_cookies.txt` (e.g., `youtube_cookies.txt`)

## Development

### Running Tests

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run with coverage
pytest --cov=video_transcriber
```

### Code Style

The project uses:
- Black for code formatting
- isort for import sorting
- mypy for type checking
- pylint for linting

```bash
# Format code
black video_transcriber

# Sort imports
isort video_transcriber

# Type check
mypy video_transcriber

# Lint
pylint video_transcriber
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- OpenAI for Whisper and GPT APIs
- yt-dlp developers for the excellent download tool
- The open-source community

## Disclaimer

This tool is for educational purposes only. Please respect the terms of service of YouTube, Bilibili, and content creators' rights. Always ensure you have permission to download and process video content.