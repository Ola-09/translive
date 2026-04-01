import subprocess
import tempfile
import os
from pathlib import Path

def extract_audio(input_path: str, output_path: str):
    """
    Extract audio from video file and convert to WAV mono 16kHz using ffmpeg subprocess.
    Includes -y to overwrite and a 120s timeout to prevent hangs.
    """
    # Optimization: Skip FFmpeg if file is already a .wav
    if input_path.endswith(".wav") and input_path == output_path:
        print(f"⏩ Skipping extraction for already valid WAV: {input_path}")
        return output_path

    print(f"🎬 Extracting audio from {input_path} to {output_path}...")
    
    # Check if input file exists
    if not os.path.exists(input_path):
        print(f"❌ Input file not found: {input_path}")
        raise FileNotFoundError(f"Input file not found: {input_path}")

    cmd = [
        "ffmpeg",
        "-y",                  # Overwrite output files without asking
        "-i", input_path,      # Input file
        "-ar", "16000",        # Set audio sampling rate to 16kHz
        "-ac", "1",            # Set audio channels to 1 (mono)
        "-f", "wav",           # Force wav format
        output_path            # Output file
    ]

    try:
        # Use capture_output=True (available in Python 3.7+)
        # instead of capture_stdout/capture_stderr which were incorrect
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120        # 2 minute timeout for larger files
        )
        
        if result.returncode != 0:
            print(f"❌ FFmpeg error (code {result.returncode}):\n{result.stderr}")
            raise Exception(f"FFmpeg failed with exit code {result.returncode}")
            
        print("✅ Audio extraction complete.")
        return output_path

    except subprocess.TimeoutExpired:
        print(f"❌ FFmpeg extraction timed out for: {input_path}")
        raise Exception("FFmpeg extraction timed out")
    except Exception as e:
        print(f"❌ Unexpected error during extraction: {str(e)}")
        raise e

def extract_audio_to_temp(input_path: str) -> str:
    """
    Extract audio to a temporary WAV file
    """
    # Optimization: If it's already a wav, just return the path (careful with cleanup later)
    if input_path.endswith(".wav"):
        return input_path

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
        temp_path = temp_file.name

    extract_audio(input_path, temp_path)
    return temp_path
