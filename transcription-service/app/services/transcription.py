from typing import List, Dict, Any
from faster_whisper import WhisperModel
from app.config import WHISPER_MODEL
import asyncio
import concurrent.futures

# Global model instance
model = None

def get_model() -> WhisperModel:
    """Lazy initialization of the Whisper model"""
    global model
    if model is None:
        print(f"📥 Initializing Whisper model '{WHISPER_MODEL}' on CPU...")
        # Using int8 quantization for better performance on CPU
        model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8", cpu_threads=4)
        print("✅ Model initialized.")
    return model

def _run_transcription(file_path: str) -> Dict[str, Any]:
    """Internal synchronous function to run transcription and iterate segments"""
    whisper_model = get_model()
    
    print(f"🎙️ Starting transcription process for {file_path}...")
    
    # Advanced transcription parameters for stability and accuracy
    segments, info = whisper_model.transcribe(
        file_path,
        beam_size=5,
        vad_filter=True,
        vad_parameters=dict(
            min_silence_duration_ms=250,  # lower = better coverage
            speech_pad_ms=200
        ),
        chunk_length=30,  # Force 30s chunking
        language="en"     # Force English for better stability (distil models are usually language-specific)
    )

    text = ""
    segment_list = []
    print("📖 Processing segments...")
    
    for i, segment in enumerate(segments):
        # Filter out low-quality/short segments (hallucinations)
        clean_text = segment.text.strip()
        if len(clean_text) <= 3:
            continue

        print(f"  [Segment {i}] {segment.start:.2f}s -> {segment.end:.2f}s: {clean_text}")
        text += clean_text + " "
        segment_list.append({
            "start": segment.start,
            "end": segment.end,
            "text": clean_text
        })
        
    final_text = text.strip()
    print(f"✅ Transcription finished. Total segments: {len(segment_list)}")

    return {
        "text": final_text,
        "segments": segment_list,
        "language": info.language,
        "language_probability": info.language_probability
    }

async def transcribe_audio(file_path: str) -> Dict[str, Any]:
    """Async wrapper for transcription to prevent blocking the event loop"""
    print(f"📥 Preparing transcription for: {file_path}")
    
    loop = asyncio.get_running_loop()
    
    # Run the heavy CPU task in a thread pool executor
    with concurrent.futures.ThreadPoolExecutor() as pool:
        result = await loop.run_in_executor(pool, _run_transcription, file_path)
        
    return result