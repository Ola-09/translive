import yt_dlp  # type: ignore
from app.utils.security import download_file
from app.config import MAX_FILE_SIZE, DOWNLOAD_TIMEOUT

def is_youtube_url(url: str) -> bool:
    """Check if URL is from YouTube or similar platforms"""
    return any(domain in url.lower() for domain in [
        "youtube.com", "youtu.be", "vimeo.com", "dailymotion.com",
        "twitch.tv", "facebook.com", "instagram.com", "tiktok.com"
    ])

def download_from_url(url: str, output_path: str) -> None:
    """Download media from URL, handling different platforms"""
    if is_youtube_url(url):
        download_with_ytdlp(url, output_path)
    else:
        download_file(url, output_path, MAX_FILE_SIZE)

def download_with_ytdlp(url: str, output_path: str) -> None:
    """Download using yt-dlp for supported platforms with timeout"""
    ydl_opts = {
        'format': 'bestaudio/best',  # Download best audio
        'outtmpl': output_path.replace('.wav', '.%(ext)s'),
        'quiet': True,
        'no_warnings': True,
        'restrictfilenames': True,
        'noplaylist': True,
        'socket_timeout': 30,  # Socket timeout
        'socket_chunk_size': 65536,  # Chunk size for streaming
        'ratelimit': 500000,  # 500KB/s rate limit to prevent overload
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print(f"📥 Starting download from {url}")
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            print(f"✓ Download complete: {filename}")
            return filename
    except Exception as e:
        raise ValueError(f"yt-dlp download failed: {str(e)}")