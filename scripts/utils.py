import json
import shutil
from pathlib import Path

ROOT = Path(__file__).parent.parent


def get_ffmpeg() -> str:
    """Return ffmpeg executable path — system install preferred, bundled as fallback."""
    system = shutil.which("ffmpeg")
    if system:
        return system
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        raise RuntimeError("ffmpeg not found. Install from https://ffmpeg.org/download.html")


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
