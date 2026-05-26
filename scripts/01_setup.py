"""Verify environment: Python version, required packages, and ffmpeg on PATH."""
import sys
import shutil
from pathlib import Path

def check_python():
    assert sys.version_info >= (3, 9), f"Python 3.9+ required, got {sys.version}"
    print(f"  Python {sys.version.split()[0]}")

def check_packages():
    packages = ["moviepy", "whisper", "ffmpeg", "PIL", "numpy", "imageio"]
    for pkg in packages:
        __import__(pkg)
        print(f"  {pkg} OK")

def check_ffmpeg():
    sys.path.insert(0, str(Path(__file__).parent))
    from utils import get_ffmpeg
    path = get_ffmpeg()
    print(f"  ffmpeg at {path}")

if __name__ == "__main__":
    print("Checking environment...")
    check_python()
    check_packages()
    check_ffmpeg()
    print("All checks passed.")
