# Bilibili Download Troubleshooting Guide

## SSL Error Fix

If you're getting SSL errors when downloading from Bilibili, here are solutions:

### 1. Update yt-dlp
```bash
pip install --upgrade yt-dlp
```

### 2. Update SSL certificates
```bash
# macOS
brew upgrade ca-certificates

# Ubuntu/Debian
sudo apt-get update && sudo apt-get install ca-certificates

# Python certificates
pip install --upgrade certifi
```

### 3. Export Bilibili Cookies

Many Bilibili videos require authentication. To export cookies:

1. Install browser extension: "Get cookies.txt LOCALLY" or "EditThisCookie"
2. Log into Bilibili.com
3. Export cookies while on Bilibili
4. Save as `bilibili_cookies.txt` in the project directory

### 4. Manual Download (Last Resort)

If automated download fails:

1. Go to the video URL shown in the error
2. Use browser extensions or online tools to download the video
3. Extract audio using FFmpeg:
   ```bash
   ffmpeg -i video.mp4 -vn -acodec mp3 -ab 192k VIDEO_ID.mp3
   ```
4. Place the MP3 file in the `audio/` directory with the video ID as filename

### 5. Alternative Tools

You can also try:

- **you-get**: `pip install you-get && you-get -o audio/ VIDEO_URL`
- **annie**: Download from https://github.com/iawia002/annie
- **BBDown**: Bilibili-specific downloader

### 6. Use YouTube Instead

If Bilibili continues to have issues, try searching on YouTube:
```bash
python main.py "product name" --platform youtube
```

## Common Issues

### "SSL: UNEXPECTED_EOF_WHILE_READING"
This is a known issue with Bilibili's SSL configuration. The updated code includes multiple workarounds:
- SSL verification is disabled for Bilibili
- Multiple download methods are tried
- Subprocess with environment variables to bypass SSL

### "Video requires login"
- Export cookies as described above
- Some videos are member-only and cannot be downloaded

### "Region restricted"
- Some videos are only available in certain regions
- The tool tries to bypass with geo settings, but may not always work

## Testing

To test if Bilibili download works:
```bash
# Test with a known public video
python main.py "test" --platform bilibili --max-videos 1
```

If this fails, try the manual download method described above.