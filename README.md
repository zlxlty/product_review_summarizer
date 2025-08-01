# YouTube Product Review Transcriber

This program searches for YouTube product reviews, downloads their audio, transcribes them using OpenAI's Whisper API, and generates summaries using GPT.

## Features

- Search YouTube for top product review videos
- Download audio from YouTube videos
- Transcribe audio using OpenAI's Whisper API
- Generate summaries using OpenAI's GPT models
- Save transcripts and summaries as text files

## Prerequisites

- Python 3.8 or higher
- FFmpeg installed on your system
- OpenAI API key

## Installation

1. Clone this repository or download the files

2. Install FFmpeg:
   - macOS: `brew install ffmpeg`
   - Ubuntu/Debian: `sudo apt-get install ffmpeg`
   - Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html)

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up your OpenAI API key:
   - Copy `.env.example` to `.env`
   - Add your OpenAI API key to the `.env` file:
     ```
     OPENAI_API_KEY=your_actual_api_key_here
     ```

## Usage

Basic usage:
```bash
python main.py "product name"
```

Example:
```bash
python main.py "iPhone 15 Pro"
```

With options:
```bash
# Process only 2 videos
python main.py "MacBook Pro M3" --max-videos 2

# Use API key from command line (not recommended for security)
python main.py "AirPods Pro" --api-key your_api_key
```

## Output

The program creates three directories:
- `audio/` - Downloaded audio files (MP3 format)
- `transcripts/` - Full transcriptions of the videos
- `summaries/` - AI-generated summaries of the reviews

Each transcript and summary file includes:
- Video title
- Channel name
- Video URL
- Processing date
- Content (transcript or summary)

## Command Line Arguments

- `product` (required): Name of the product to search reviews for
- `--max-videos`: Maximum number of videos to process (default: 3)
- `--api-key`: OpenAI API key (optional, uses environment variable by default)

## API Costs

This program uses:
- OpenAI Whisper API for transcription (~$0.006 per minute of audio)
- OpenAI GPT API for summarization (~$0.0005-0.002 per summary)

## Troubleshooting

1. **FFmpeg not found error**: Make sure FFmpeg is installed and in your system PATH
2. **API key error**: Ensure your OpenAI API key is valid and has sufficient credits
3. **Download errors**: Some videos may be restricted or unavailable
4. **Large file error**: Videos longer than ~2.5 hours may exceed OpenAI's 25MB limit
5. **"Sign in to confirm you're not a bot" error**: 
   - This is YouTube's anti-bot protection
   - See `export_cookies_guide.md` for solutions
   - Quick fix: Export YouTube cookies from your browser
   - Alternative: Manually download audio files and place in `audio/` directory

## License

This project is for educational purposes. Please respect YouTube's Terms of Service and content creators' rights.