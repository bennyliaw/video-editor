"""Apply trim + effects based on analysis.json and export final video."""
import os
import sys
import wave
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from utils import ROOT, load_json, get_ffmpeg

ANALYSIS = ROOT / "analysis.json"
OUTPUT = ROOT / "output" / "final_edit.mp4"
BGM_PATH = ROOT / "audio" / "bgm.mp3"
SAMPLE_RATE = 44100


# ── Image effects ──────────────────────────────────────────────────────────────

def warm_grade(frame):
    img = Image.fromarray(frame)
    r, g, b = img.split()
    r = r.point(lambda x: min(255, int(x * 1.08)))
    g = g.point(lambda x: min(255, int(x * 1.03)))
    return np.array(Image.merge("RGB", (r, g, b)))


def brightness_boost(frame):
    return np.clip(frame.astype(np.int32) + 20, 0, 255).astype(np.uint8)


def combined_grade(frame):
    return warm_grade(brightness_boost(frame))


# ── Still image loader ─────────────────────────────────────────────────────────

def load_still_clip(path: str, duration: float, video_size: tuple):
    """Open an image, center-crop to match video_size aspect ratio, return ImageClip."""
    from moviepy import ImageClip

    img = Image.open(path).convert("RGB")
    vw, vh = video_size
    scale = max(vw / img.width, vh / img.height)
    new_w = int(img.width * scale)
    new_h = int(img.height * scale)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    left = (new_w - vw) // 2
    top  = (new_h - vh) // 2
    img = img.crop((left, top, left + vw, top + vh))
    return ImageClip(np.array(img), duration=duration)


# ── Sushi sticker ──────────────────────────────────────────────────────────────

def make_sushi_sticker(width=380, height=120):
    """Draw a rounded product-label sticker 'SUSHI ROLL' using Pillow."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle(
        [4, 4, width - 4, height - 4],
        radius=30,
        fill=(255, 205, 0, 245),
        outline=(220, 90, 0, 255),
        width=6,
    )

    emoji_font_path = Path("C:/Windows/Fonts/seguiemj.ttf")
    bold_font_path  = Path("C:/Windows/Fonts/arialbd.ttf")

    label = "SUSHI ROLL \U0001f363"  # 🍣
    if emoji_font_path.exists():
        try:
            font = ImageFont.truetype(str(emoji_font_path), 50)
        except Exception:
            font = ImageFont.truetype(str(bold_font_path), 48)
            label = "SUSHI ROLL !"
    else:
        font = ImageFont.truetype(str(bold_font_path), 48)
        label = "SUSHI ROLL !"

    bbox = draw.textbbox((0, 0), label, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (width - tw) // 2
    y = (height - th) // 2 - 2

    draw.text((x + 2, y + 3), label, font=font, fill=(140, 50, 0, 180))
    draw.text((x, y), label, font=font, fill=(60, 15, 0, 255))

    return np.array(img)


# ── Background music generator ─────────────────────────────────────────────────

def generate_bgm(path: Path, duration: float):
    """Generate a cheerful upbeat melody with numpy and export as MP3."""
    bpm = 128
    beat = 60.0 / bpm

    melody_pattern = [
        (523.25, 0.5), (659.25, 0.5), (783.99, 0.5), (880.00, 0.5),
        (783.99, 0.5), (659.25, 0.5), (523.25, 1.0),
        (587.33, 0.5), (659.25, 0.5), (783.99, 0.5), (880.00, 1.0),
        (783.99, 0.5), (659.25, 0.5), (587.33, 0.5), (523.25, 1.0),
        (392.00, 0.5), (440.00, 0.5), (523.25, 0.5), (659.25, 0.5),
        (783.99, 0.5), (659.25, 0.5), (523.25, 0.5), (440.00, 1.0),
        (440.00, 0.5), (523.25, 0.5), (659.25, 0.5), (783.99, 0.5),
        (880.00, 0.5), (783.99, 0.5), (659.25, 0.5), (523.25, 2.0),
    ]

    chunks = []
    for freq, beats in melody_pattern:
        n = int(beat * beats * SAMPLE_RATE)
        t = np.linspace(0, beat * beats, n, endpoint=False)
        tone = 0.22 * np.sin(2 * np.pi * freq * t)
        tone += 0.06 * np.sin(2 * np.pi * freq * 2 * t)
        attack  = min(int(0.015 * SAMPLE_RATE), n // 4)
        release = min(int(0.10 * SAMPLE_RATE), n // 4)
        env = np.ones(n)
        env[:attack]  = np.linspace(0, 1, attack)
        env[-release:] = np.linspace(1, 0, release)
        chunks.append(tone * env)

    one_loop = np.concatenate(chunks)
    needed = int(duration * SAMPLE_RATE)
    loops = int(np.ceil(needed / len(one_loop)))
    audio = np.tile(one_loop, loops)[:needed]

    fade = min(int(2.0 * SAMPLE_RATE), len(audio) // 4)
    audio[:fade]  *= np.linspace(0, 1, fade)
    audio[-fade:] *= np.linspace(1, 0, fade)

    audio_int = (audio * 32767).astype(np.int16)
    wav_path = path.with_suffix(".wav")
    with wave.open(str(wav_path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(audio_int.tobytes())

    ffmpeg = get_ffmpeg()
    subprocess.run(
        [ffmpeg, "-i", str(wav_path), "-q:a", "3", str(path), "-y", "-loglevel", "error"],
        check=True,
    )
    wav_path.unlink()
    print(f"  Generated upbeat BGM -> {path.name}")


# ── Caption builder (Pillow-based, full emoji support) ─────────────────────────

def _safe_text(text: str) -> str:
    """Remove characters outside Latin-1 + common punctuation that Pillow
    can't encode on Windows (emoji, etc.), so rendering never fails."""
    result = []
    for ch in text:
        cp = ord(ch)
        if cp < 0x250 or ch in "…–—":
            result.append(ch)
    return "".join(result).strip()


def render_caption_image(text: str, font_size: int, frame_width: int) -> np.ndarray:
    """Render a caption string to an RGBA numpy array using Pillow."""
    text = _safe_text(text)
    emoji_font_path  = Path("C:/Windows/Fonts/seguiemj.ttf")
    bold_font_path   = Path("C:/Windows/Fonts/arialbd.ttf")

    fp = str(emoji_font_path) if emoji_font_path.exists() else str(bold_font_path)
    font = ImageFont.truetype(fp, font_size)

    max_w = frame_width - 80
    dummy = Image.new("RGBA", (1, 1))
    dd = ImageDraw.Draw(dummy)

    words = text.split()
    lines, line = [], []
    for w in words:
        test = " ".join(line + [w])
        bbox = dd.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] > max_w and line:
            lines.append(" ".join(line))
            line = [w]
        else:
            line.append(w)
    if line:
        lines.append(" ".join(line))

    pad = 20
    stroke = 3
    line_bboxes = [dd.textbbox((0, 0), l, font=font) for l in lines]
    line_h = max(b[3] - b[1] for b in line_bboxes) if line_bboxes else font_size
    total_h = len(lines) * (line_h + 6) + pad * 2
    total_w = max((b[2] - b[0]) for b in line_bboxes) + pad * 2 + stroke * 2

    img = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle(
        [0, 0, total_w - 1, total_h - 1],
        radius=16,
        fill=(0, 0, 0, 140),
    )

    y = pad
    for l, bb in zip(lines, line_bboxes):
        lw = bb[2] - bb[0]
        x = (total_w - lw) // 2
        for dx, dy in [(-stroke, 0), (stroke, 0), (0, -stroke), (0, stroke),
                        (-stroke, -stroke), (stroke, stroke)]:
            draw.text((x + dx, y + dy), l, font=font, fill=(0, 0, 0, 220))
        draw.text((x, y), l, font=font, fill=(255, 255, 255, 255))
        y += line_h + 6

    return np.array(img)


def make_caption(text, duration, v_pos, font_size, frame_size):
    """Return an ImageClip caption positioned vertically at v_pos (0-1)."""
    from moviepy import ImageClip

    arr  = render_caption_image(text, font_size, frame_size[0])
    clip = ImageClip(arr, duration=duration)

    frame_w, frame_h = frame_size
    img_w, img_h = arr.shape[1], arr.shape[0]
    x = (frame_w - img_w) // 2
    y = int(v_pos * frame_h) - img_h // 2
    y = max(0, min(y, frame_h - img_h))

    return clip.with_position((x, y))


# ── Main ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if not ANALYSIS.exists():
        sys.exit("analysis.json not found.")

    os.environ["IMAGEIO_FFMPEG_EXE"] = get_ffmpeg()

    from moviepy import (
        VideoFileClip, ImageClip, CompositeVideoClip,
        concatenate_videoclips, AudioFileClip, CompositeAudioClip,
    )
    from moviepy.video.fx import FadeIn, FadeOut

    data         = load_json(ANALYSIS)
    segments_cfg = data["segments"]
    captions_cfg = data.get("captions", [])
    effects      = data.get("effects", {})
    video_path   = data["video"]
    stills_cfg   = data.get("still_images", [])

    # ── Build speed-ramped video segments ──────────────────────────────────
    print("Building video segments...")
    segs = []
    for s in segments_cfg:
        seg = VideoFileClip(video_path).subclipped(s["start"], s["end"])
        spd = s.get("speed", 1.0)
        if spd != 1.0:
            seg = seg.with_speed_scaled(spd)
        segs.append(seg)
        print(f"  {s['start']}s-{s['end']}s @ {spd}x -> {seg.duration:.1f}s")

    video_clip = concatenate_videoclips(segs)
    print(f"  Video segments: {video_clip.duration:.1f}s  size: {video_clip.size}")

    # ── Load still images ──────────────────────────────────────────────────
    video_size = video_clip.size
    opening_stills = []
    closing_stills = []
    for s in stills_cfg:
        path = str(ROOT / s["path"])
        dur  = float(s.get("duration", 2))
        sc   = load_still_clip(path, dur, video_size)
        if s.get("position") == "start":
            opening_stills.append(sc)
            print(f"  Opening still: {s['path']} ({dur}s)")
        elif s.get("position") == "end":
            closing_stills.append(sc)
            print(f"  Closing still: {s['path']} ({dur}s)")

    # ── Concatenate everything FIRST, then grade + fades ──────────────────
    all_clips = [*opening_stills, video_clip, *closing_stills]
    full = concatenate_videoclips(all_clips)
    print(f"  Full sequence: {full.duration:.1f}s")

    if effects.get("color_grade") or effects.get("brightness_boost"):
        full = full.image_transform(combined_grade)
        print("  Applied warm grade + brightness boost")

    fx_list = []
    if effects.get("fade_in"):
        fx_list.append(FadeIn(0.8))
    if effects.get("fade_out"):
        fx_list.append(FadeOut(0.8))
    if fx_list:
        full = full.with_effects(fx_list)

    # ── Build composite layers ─────────────────────────────────────────────
    layers = [full]
    frame_w, frame_h = full.size

    # Still offsets: captions/sticker times are relative to full sequence start
    still_offset = sum(s.duration for s in opening_stills)

    # Sushi sticker overlay (first N seconds of full sequence)
    sushi_until = effects.get("sushi_overlay_until", 0)
    if sushi_until > 0:
        sticker_arr = make_sushi_sticker()
        try:
            sticker = (
                ImageClip(sticker_arr, duration=sushi_until)
                .with_position(("center", 0.28), relative=True)
            )
            layers.append(sticker)
            print("  Added sushi sticker")
        except Exception as e:
            print(f"  Sticker skipped: {e}")

    # Captions — clip_start/clip_end are relative to full sequence (stills + video)
    for cap in captions_cfg:
        dur   = cap["clip_end"] - cap["clip_start"]
        pos   = cap.get("position", "bottom")
        size  = cap.get("size", 48)
        v_pos = 0.82 if pos == "bottom" else 0.45

        try:
            txt = make_caption(cap["text"], dur, v_pos, size, full.size)
            txt = txt.with_start(cap["clip_start"])
            layers.append(txt)
            print(f"  Caption [{cap['clip_start']}s-{cap['clip_end']}s]: {cap['text'][:45]}")
        except Exception as e:
            print(f"  Caption failed ({e}), skipping")

    final = CompositeVideoClip(layers, size=full.size)

    # ── Background music only (original audio dropped — speeds too high) ──
    if effects.get("music"):
        if not BGM_PATH.exists():
            generate_bgm(BGM_PATH, final.duration + 2)

        try:
            bgm_raw = AudioFileClip(str(BGM_PATH))
            if bgm_raw.duration < final.duration:
                import math
                from moviepy import concatenate_audioclips
                loops = math.ceil(final.duration / bgm_raw.duration)
                bgm = concatenate_audioclips([bgm_raw] * loops)
            else:
                bgm = bgm_raw
            bgm = bgm.subclipped(0, final.duration)
            bgm = bgm.with_volume_scaled(0.85)
            final = final.with_audio(bgm)
            print("  BGM at 85% volume (original audio replaced)")
        except Exception as e:
            print(f"  Music failed ({e}), continuing without")

    # ── Export ────────────────────────────────────────────────────────────
    OUTPUT.parent.mkdir(exist_ok=True)
    print(f"\nExporting -> {OUTPUT}")
    final.write_videofile(
        str(OUTPUT),
        codec="libx264",
        audio_codec="aac",
        fps=30,
        logger="bar",
        ffmpeg_params=["-crf", "23"],
    )

    size_mb = OUTPUT.stat().st_size / 1_000_000
    print(f"\nOutput: {OUTPUT}  ({size_mb:.1f} MB)")
    print("Done.")
