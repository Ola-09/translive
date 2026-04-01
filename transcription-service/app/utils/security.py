import ipaddress
from urllib.parse import urlparse
import requests
from app.config import MAX_FILE_SIZE, DOWNLOAD_TIMEOUT

def is_valid_url(url: str) -> bool:
    """Validate URL format and scheme"""
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except:
        return False

def is_internal_ip(url: str) -> bool:
    """Check if URL resolves to internal/private IP addresses"""
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname
        if not hostname:
            return False

        # Resolve hostname to IP
        import socket
        ip = socket.gethostbyname(hostname)

        # Check if private/internal
        addr = ipaddress.ip_address(ip)
        return addr.is_private or addr.is_loopback or addr.is_link_local
    except:
        return True  # If can't resolve, assume internal for safety

def download_file(url: str, output_path: str, max_size: int = MAX_FILE_SIZE) -> None:
    """Download file with size limit and timeout"""
    try:
        with requests.get(url, stream=True, timeout=DOWNLOAD_TIMEOUT) as response:
            response.raise_for_status()

            # Check content length if available
            content_length = response.headers.get('content-length')
            if content_length and int(content_length) > max_size:
                raise ValueError(f"File too large: {int(content_length) / 1024 / 1024:.1f}MB exceeds {max_size / 1024 / 1024:.1f}MB limit")

            downloaded = 0
            chunk_size = 8192
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:
                        downloaded += len(chunk)
                        if downloaded > max_size:
                            raise ValueError(f"Download exceeded size limit ({max_size / 1024 / 1024:.1f}MB)")
                        f.write(chunk)
    except requests.Timeout:
        raise ValueError(f"Download timeout (exceeded {DOWNLOAD_TIMEOUT}s)")
    except requests.RequestException as e:
        raise ValueError(f"Download failed: {str(e)}")