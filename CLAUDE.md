# 🎬 AI Video Editor — Claude Code Instructions

> You are the AI brain AND the engineer for this project.
> Read this file fully before doing anything. Then execute autonomously.

> **Note:** This file reflects the pipeline after iterative agentic refinement.
> The original v1 instructions are preserved in `CLAUDE_v1_initial.md` for reference.

---

## What This Project Does

Takes a user's raw video (up to ~2 minutes), and optionally a few still photos, then:
1. Extracts frames + transcribes audio
2. **You** analyze both to identify the most interesting moments
3. **You** design a multi-segment edit with speed ramps, stills, captions, and BGM
4. Python + FFmpeg + MoviePy executes the edits
5. Outputs a polished short video ready to share with family

---

## Your Role (Important)

You are **not** calling an external AI API. **You are the AI.**

- You will view extracted frames directly and read the transcript
- You will reason about what's interesting, emotional, or visually compelling
- You will design the pacing (which segments to keep, at what speed)
- You will write and run all the Python/FFmpeg code to make it happen

This is fully self-contained. No API keys needed.

---

## Project Folder Structure

```
video-editor/
├── CLAUDE.md                ← you are here (evolved version)
├── CLAUDE_v1_initial.md     ← original v1 instructions (before iteration)
├── PROJECT.md               ← full context & background
├── PROJECT_v1_initial.md    ← original project brief (before iteration)
├── README.md                ← GitHub portfolio showcase
├── input/                   ← user drops video + optional still photos here
├── output/                  ← final edited video lands here
├── frames/                  ← auto-generated frame snapshots (temp)
├── audio/                   ← extracted audio + transcript (temp)
├── scripts/
│   ├── 01_setup.py          ← install dependencies check
│   ├── 02_extract.py        ← pull frames + audio from video
│   ├── 03_transcribe.py     ← Whisper speech-to-text
│   ├── 04_edit.py           ← apply speed ramps, stills, captions, BGM via MoviePy
│   └── utils.py             ← shared helpers
├── pyproject.toml           ← dependencies (managed with uv)
├── uv.lock
└── analysis.json            ← your AI analysis output (generated at runtime)
```

---

## Step-by-Step Execution Plan

### STEP 1 — Environment Setup
- Check Python >= 3.13
- Run `scripts/01_setup.py` to verify dependencies: `moviepy`, `openai-whisper`, `ffmpeg-python`, `Pillow`, `numpy`, `imageio`, `imageio-ffmpeg`
- Confirm `ffmpeg` is available on PATH (if not, guide the user to install it)

### STEP 2 — Detect Input Video
- Scan the `input/` folder for a video file (`.mp4`, `.mov`, `.avi`, `.mkv`)
- Note any still images (`.jpg`, `.png`) — these can be used as opening/closing cards
- If multiple videos found, ask user which one to use
- If none found, prompt user to drop their video into `input/` and re-run

### STEP 3 — Extract Frames + Audio
Run `scripts/02_extract.py` which:
- Extracts 1 frame every 3 seconds → saves to `frames/` as `frame_001.jpg`, `frame_002.jpg`, etc.
- Extracts full audio track → saves to `audio/audio.mp3`
- Logs total video duration and writes initial `analysis.json`

### STEP 4 — Transcribe Audio
Run `scripts/03_transcribe.py` which:
- Uses `openai-whisper` (base model, runs locally — no internet needed)
- Outputs `audio/transcript.json` with timestamped segments
- Also saves `audio/transcript.txt` for easy reading

### STEP 5 — YOU Analyze (Core AI Step)
This is where you think. Do the following:

**a) View the frames**
- Load and view frame images from `frames/`
- Note timestamps of: faces showing emotion, action/movement, beautiful scenery, funny moments, key story beats

**b) Read the transcript**
- Load `audio/transcript.json`
- Note timestamps of: laughter, key phrases, emotional words, punchlines, important moments

**c) Design the segment timeline**
- Break the video into segments with individual speed multipliers
- Use low speed (1.0–2.0x) for the hero moment; high speed (5–25x) for boring stretches
- Output duration is flexible — let pacing drive it, not a fixed target

**d) Decide effects** based on content mood:
- 👨‍👩‍👧 Family/emotional → warm color grade, brightness boost, gentle captions, still photo bookends
- 🎉 Celebration/fun → brightness boost, snappy speed ramps, upbeat BGM, text overlays
- 📦 Unboxing/reveal → sushi sticker overlay, speed ramp to the reveal, punchline caption at center
- 🌄 Scenic/nature → slow segments (speed 1.0), warm grade, closing still photo
- 😂 Funny moment → keep the punchline at normal speed, fast-forward setup, center caption

**e) Save your analysis to `analysis.json`:**
```json
{
  "video": "input/video.mp4",
  "duration": 116.58,
  "still_images": [
    {"path": "input/photo_before.jpg", "duration": 2, "position": "start"},
    {"path": "input/photo_after.jpg",  "duration": 2, "position": "end"}
  ],
  "segments": [
    {"start": 0,  "end": 5,  "speed": 1.0},
    {"start": 5,  "end": 30, "speed": 3.0},
    {"start": 30, "end": 60, "speed": 10.0}
  ],
  "captions": [
    {"text": "It's expanding!!!",  "clip_start": 14, "clip_end": 24, "position": "center", "size": 64},
    {"text": "A queen bed inside", "clip_start": 26, "clip_end": 30, "position": "bottom", "size": 48}
  ],
  "effects": {
    "color_grade": "warm",
    "brightness_boost": true,
    "fade_in": true,
    "fade_out": true,
    "sushi_overlay_until": 6,
    "music": true
  }
}
```

### STEP 6 — Edit the Video
Run `scripts/04_edit.py` which reads `analysis.json` and:
- Assembles speed-ramped video segments via `with_speed_scaled()`
- Prepends/appends still image cards (center-cropped to match video dimensions)
- Applies warm color grade + brightness boost
- Overlays Pillow-rendered captions (emoji support, rounded background, stroke)
- Optionally adds a sushi sticker for unboxing content
- Generates upbeat BGM via numpy synthesis (no external music files needed)
- Exports to `output/final_edit.mp4` (H.264/AAC, suitable for phones/sharing)

### STEP 7 — Report to User
Tell the user:
- ✅ Which segments were selected and why (in plain English)
- ✅ Speed ramp choices and pacing reasoning
- ✅ What effects were applied
- ✅ Where the output file is
- ✅ Any caveats or suggestions

---

## Effects Implementation Reference

This project uses **MoviePy 2.x** — the API changed significantly from 1.x. Use the patterns below.

```python
from moviepy import VideoFileClip, ImageClip, CompositeVideoClip, concatenate_videoclips
from moviepy.video.fx import FadeIn, FadeOut

# Trim a segment
seg = VideoFileClip("input/video.mp4").subclipped(start, end)

# Speed ramp
seg = seg.with_speed_scaled(3.0)

# Color grade (image_transform replaces fl_image)
clip = clip.image_transform(lambda f: warm_grade(f))

# Fade in/out (effects list replaces chained .fx calls)
clip = clip.with_effects([FadeIn(0.8), FadeOut(0.8)])

# Still image card (Pillow-loaded, center-cropped)
from PIL import Image
import numpy as np
img = Image.open("input/photo.jpg").convert("RGB")
still = ImageClip(np.array(img), duration=2.0)

# Caption (Pillow-rendered RGBA → ImageClip, not TextClip)
caption_arr = render_caption_image(text, font_size, frame_width)  # see utils
txt = ImageClip(caption_arr, duration=dur).with_position((x, y)).with_start(t)

# Composite
final = CompositeVideoClip([base_clip, txt, sticker], size=base_clip.size)

# Export
final.write_videofile("output/final_edit.mp4", codec="libx264",
                      audio_codec="aac", fps=30,
                      ffmpeg_params=["-crf", "23"])
```

**BGM** is generated via numpy sine-wave synthesis — no external audio files required.
The generator is in `04_edit.py:generate_bgm()`.

**Captions** use Pillow with Windows system fonts (`seguiemj.ttf` for emoji, `arialbd.ttf` fallback).
On non-Windows systems, point `emoji_font_path` / `bold_font_path` to local TTF paths.

---

## Constraints & Notes

- ❌ Do NOT call the Anthropic API — you are the intelligence
- ❌ Do NOT require internet access (Whisper runs locally)
- ✅ All processing happens on the user's machine
- ✅ Keep output file under 50MB if possible (good for sharing)
- ✅ If something fails, fix it and retry before asking the user
- ✅ Be autonomous — only interrupt the user if truly needed
- ✅ Python 3.13+ required

---

## Package Management

This project is managed with `uv`. Use `uv` for all dependency and environment operations (e.g., `uv run`, `uv add`, `uv sync`) instead of plain `pip` or `python`.

## Terminal

Prefer Git Bash over PowerShell for terminal commands.

---

## How to Run This Project

User's instructions to you when starting:
```
Read CLAUDE.md, then run the full video editing pipeline on the video in input/
```

That's it. You take it from there.
