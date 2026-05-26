# 🎬 AI Video Editor — Claude Code Instructions

> You are the AI brain AND the engineer for this project.
> Read this file fully before doing anything. Then execute autonomously.

---

## What This Project Does

Takes a user's raw video (up to ~2 minutes), and:
1. Extracts frames + transcribes audio
2. **You** analyze both to identify the most interesting ~25 seconds
3. **You** decide what visual effects best suit the content
4. Python + FFmpeg executes the edits
5. Outputs a polished short video ready to share with family

---

## Your Role (Important)

You are **not** calling an external AI API. **You are the AI.**

- You will view extracted frames directly and read the transcript
- You will reason about what's interesting, emotional, or visually compelling
- You will decide which effects fit the mood
- You will write and run all the Python/FFmpeg code to make it happen

This is fully self-contained. No API keys needed.

---

## Project Folder Structure

```
video-editor/
├── CLAUDE.md              ← you are here
├── PROJECT.md             ← full context & background
├── input/                 ← user drops their video file here
├── output/                ← final edited video lands here
├── frames/                ← auto-generated frame snapshots (temp)
├── audio/                 ← extracted audio + transcript (temp)
├── scripts/
│   ├── 01_setup.py        ← install dependencies check
│   ├── 02_extract.py      ← pull frames + audio from video
│   ├── 03_transcribe.py   ← Whisper speech-to-text
│   ├── 04_edit.py         ← apply trim + effects via MoviePy/FFmpeg
│   └── utils.py           ← shared helpers
├── requirements.txt
└── analysis.json          ← your AI analysis output (generated at runtime)
```

---

## Step-by-Step Execution Plan

### STEP 1 — Environment Setup
- Check Python >= 3.9
- Run `scripts/01_setup.py` to verify/install: `moviepy`, `openai-whisper`, `ffmpeg-python`, `Pillow`, `numpy`
- Confirm `ffmpeg` is available on PATH (if not, guide the user to install it)

### STEP 2 — Detect Input Video
- Scan the `input/` folder for a video file (`.mp4`, `.mov`, `.avi`, `.mkv`)
- If multiple files found, ask user which one to use
- If none found, prompt user to drop their video into `input/` and re-run

### STEP 3 — Extract Frames + Audio
Run `scripts/02_extract.py` which:
- Extracts 1 frame every 3 seconds → saves to `frames/` as `frame_000.jpg`, `frame_003.jpg`, etc.
- Extracts full audio track → saves to `audio/audio.mp3`
- Logs total video duration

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

**c) Score each 5-second segment**
- Combine visual + audio signals
- Pick the best contiguous ~25 seconds (can be slightly flexible: 20–30s is fine)
- Write your reasoning

**d) Decide effects** based on content mood:
- 👨‍👩‍👧 Family/emotional → soft vignette, warm color grade, gentle fade in/out, optional caption
- 🎉 Celebration/fun → brightness boost, subtle zoom punch, upbeat text overlay
- 🌄 Scenic/nature → cinematic letterbox bars, slight saturation boost, slow fade
- 🏃 Action/sport → slight speed ramp, contrast boost, sharp cuts
- 😂 Funny moment → keep cuts snappy, maybe a subtle zoom on punchline

**e) Save your analysis to `analysis.json`:**
```json
{
  "selected_start_seconds": 42,
  "selected_end_seconds": 67,
  "reasoning": "...",
  "effects": {
    "color_grade": "warm",
    "vignette": true,
    "fade_in": true,
    "fade_out": true,
    "caption": "A moment to remember 💛",
    "caption_position": "bottom"
  }
}
```

### STEP 6 — Edit the Video
Run `scripts/04_edit.py` which reads `analysis.json` and:
- Trims to selected segment
- Applies chosen effects via MoviePy
- Exports to `output/final_edit.mp4` (H.264, suitable for phones/sharing)
- Prints a summary of what was done

### STEP 7 — Report to User
Tell the user:
- ✅ Which segment was selected and why (in plain English)
- ✅ What effects were applied
- ✅ Where the output file is
- ✅ Any caveats or suggestions (e.g. "audio was unclear at X, so I prioritized visuals")

---

## Effects Implementation Reference

Use these MoviePy snippets as a starting point. Adapt as needed.

```python
from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip
from moviepy.video.fx import colorx, fadein, fadeout

# Trim
clip = VideoFileClip("input/video.mp4").subclip(start, end)

# Warm color grade (boost reds/greens slightly)
clip = clip.fl_image(lambda f: warm_grade(f))

# Vignette
clip = clip.fl_image(lambda f: apply_vignette(f))

# Fade in/out
clip = fadein(clip, 0.8)
clip = fadeout(clip, 0.8)

# Caption
txt = TextClip("A moment to remember 💛", fontsize=36, color='white',
               font='DejaVu-Sans', stroke_color='black', stroke_width=1)
txt = txt.set_position(('center', 'bottom')).set_duration(clip.duration)
final = CompositeVideoClip([clip, txt])

# Export
final.write_videofile("output/final_edit.mp4", codec="libx264",
                      audio_codec="aac", fps=30)
```

---

## Constraints & Notes

- ❌ Do NOT call the Anthropic API — you are the intelligence
- ❌ Do NOT require internet access (Whisper runs locally)
- ✅ All processing happens on the user's machine
- ✅ Keep output file under 50MB if possible (good for sharing)
- ✅ If something fails, fix it and retry before asking the user
- ✅ Be autonomous — only interrupt the user if truly needed
- ✅ Python 3.9+ assumed; ask user's OS if path issues arise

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
