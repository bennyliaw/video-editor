"""Transcribe audio using Whisper (local, no internet required)."""
import sys
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from utils import ROOT, load_json, save_json, get_ffmpeg

AUDIO_FILE = ROOT / "audio" / "audio.mp3"
TRANSCRIPT_JSON = ROOT / "audio" / "transcript.json"
TRANSCRIPT_TXT = ROOT / "audio" / "transcript.txt"

SAMPLE_RATE = 16000  # Whisper expects 16 kHz mono float32


def load_audio_numpy(path: Path) -> np.ndarray:
    """Decode audio to float32 numpy array at 16 kHz mono using bundled ffmpeg."""
    ffmpeg = get_ffmpeg()
    cmd = [
        ffmpeg, "-i", str(path),
        "-f", "s16le", "-ac", "1", "-ar", str(SAMPLE_RATE),
        "-loglevel", "error", "pipe:1",
    ]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


if __name__ == "__main__":
    if not AUDIO_FILE.exists():
        sys.exit("audio/audio.mp3 not found. Run 02_extract.py first.")

    print("Step 3 — Transcribing audio (Whisper base model)...")
    print("  (First run downloads ~150MB model — please wait)")

    import whisper
    model = whisper.load_model("base")
    audio = load_audio_numpy(AUDIO_FILE)
    result = model.transcribe(audio, verbose=False)

    segments = [
        {"start": s["start"], "end": s["end"], "text": s["text"].strip()}
        for s in result["segments"]
    ]

    save_json(TRANSCRIPT_JSON, {"segments": segments, "language": result.get("language")})

    with open(TRANSCRIPT_TXT, "w", encoding="utf-8") as f:
        for s in segments:
            f.write(f"[{s['start']:.1f}s – {s['end']:.1f}s] {s['text']}\n")

    print(f"  {len(segments)} segments transcribed.")
    print(f"  Saved to audio/transcript.json and audio/transcript.txt")
    print("Done.")
