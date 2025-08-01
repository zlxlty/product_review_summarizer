# How to Export YouTube Cookies

YouTube sometimes blocks automated downloads. Using cookies from your logged-in browser session can help bypass this.

## Method 1: Using Browser Extensions

### For Chrome/Edge:
1. Install the extension "Get cookies.txt LOCALLY"
2. Log into YouTube in your browser
3. Click the extension icon while on YouTube
4. Click "Export" or "Download"
5. Save the file as `youtube_cookies.txt` in this project directory

### For Firefox:
1. Install the extension "cookies.txt"
2. Log into YouTube in your browser
3. Click the extension icon
4. Select "Current Site" 
5. Save as `youtube_cookies.txt` in this project directory

## Method 2: Manual Alternative

If automated download still fails, you can:

1. **Use yt-dlp with cookies manually:**
   ```bash
   yt-dlp --cookies youtube_cookies.txt "VIDEO_URL" -x --audio-format mp3
   ```

2. **Use online services:**
   - Visit y2mate.com or similar services
   - Paste the YouTube URL
   - Download as MP3
   - Save with the video ID as filename in the `audio/` directory

3. **Use Invidious instances:**
   - Replace `youtube.com` with `yewtu.be` in the URL
   - Try downloading from the alternative interface

## Running the Program with Pre-downloaded Audio

If you download audio files manually:
1. Name them with the video ID (e.g., `Hw2mgrapUgg.mp3`)
2. Place them in the `audio/` directory
3. The program will detect existing files and skip downloading