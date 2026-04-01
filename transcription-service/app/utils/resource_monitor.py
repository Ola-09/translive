import psutil
import os
from app.config import MEMORY_WARNING_THRESHOLD

class ResourceMonitor:
    """Monitor system resources during processing"""

    @staticmethod
    def get_memory_usage_mb() -> float:
        """Get current process memory usage in MB"""
        try:
            process = psutil.Process(os.getpid())
            return process.memory_info().rss / 1024 / 1024
        except Exception:
            return 0.0

    @staticmethod
    def get_available_memory_mb() -> float:
        """Get available system memory in MB"""
        try:
            return psutil.virtual_memory().available / 1024 / 1024
        except Exception:
            return 0.0

    @staticmethod
    def check_memory() -> bool:
        """Check if memory usage is acceptable"""
        try:
            current = ResourceMonitor.get_memory_usage_mb()
            available = ResourceMonitor.get_available_memory_mb()
            
            if current > MEMORY_WARNING_THRESHOLD:
                print(f"⚠️  Memory warning: {current:.1f}MB used (available: {available:.1f}MB)")
                return False
        except Exception:
            pass
        return True

    @staticmethod
    def cleanup_temp_files(directory: str) -> None:
        """Remove temporary files to free up space"""
        import glob
        import os
        try:
            for file in glob.glob(f"{directory}/*"):
                if os.path.isfile(file):
                    os.remove(file)
        except Exception as e:
            print(f"Error cleaning up temp files: {e}")
