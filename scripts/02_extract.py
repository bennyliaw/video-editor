"""Extract frames (1 per 3 seconds) and audio from the input video."""
import sys
from pathlib import Path
import subprocess

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from utils import ROOT, save_json

FRAMES_DIR = ROOT / "frames"
AUDIO_DIR = ROOT / "audio"
AUDIO_OUT = AUDIO_DIR / "audio.mp3"
FRAME_INTERVAL = 3  # seconds


def find_video():
    exts = {".mp4", ".mov", ".avi", ".mkv"}
    videos = [p for p in (ROOT / "input").iterdir() if p.suffix.lower() in exts]
    if not videos:
        sys.exit("No video found in input/. Drop a video file there and re-run.")
    if len(videos) > 1:
        for i, v in enumerate(videos):
            print(f"  [{i}] {v.name}")
        idx = int(input("Multiple videos found. Enter number: "))
        return videos[idx]
    return videos[0]


def extract_frames(video: Path, ffmpeg: str):
    FRAMES_DIR.mkdir(exist_ok=True)
    for f in FRAMES_DIR.glob("*.jpg"):
        f.unlink()
    cmd = [
        ffmpeg, "-i", str(video),
        "-vf", f"fps=1/{FRAME_INTERVAL}",
        str(FRAMES_DIR / "frame_%03d.jpg"),
        "-y", "-loglevel", "error",
    ]
    subprocess.run(cmd, check=True)
    frames = sorted(FRAMES_DIR.glob("*.jpg"))
    print(f"  Extracted {len(frames)} frames (every {FRAME_INTERVAL}s)")
    return frames


def extract_audio(video: Path, ffmpeg: str):
    AUDIO_DIR.mkdir(exist_ok=True)
    cmd = [
        ffmpeg, "-i", str(video),
        "-q:a", "0", "-map", "a",
        str(AUDIO_OUT), "-y", "-loglevel", "error",
    ]
    subprocess.run(cmd, check=True)
    print(f"  Audio extracted to {AUDIO_OUT.name}")


def get_duration(video: Path, ffmpeg: str) -> float:
    ffprobe = ffmpeg.replace("ffmpeg", "ffprobe")
    import shutil
    if not shutil.which(ffprobe) and not Path(ffprobe).exists():
        # bundled exe is ffmpeg only — use ffmpeg to get duration
        result = subprocess.run(
            [ffmpeg, "-i", str(video)],
            capture_output=True, text=True,
        )
        import re
        m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", result.stderr)
        if m:
            h, m2, s = int(m.group(1)), int(m.group(2)), float(m.group(3))
            return h * 3600 + m2 * 60 + s
        return 0.0
    result = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(video)],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


if __name__ == "__main__":
    from utils import get_ffmpeg
    ffmpeg = get_ffmpeg()

    print("Step 2 — Extracting frames and audio...")
    video = find_video()
    print(f"  Input: {video.name}")
    duration = get_duration(video, ffmpeg)
    print(f"  Duration: {duration:.1f}s")
    extract_frames(video, ffmpeg)
    extract_audio(video, ffmpeg)
    save_json(ROOT / "analysis.json", {"video": str(video), "duration": duration})
    print("Done.")
