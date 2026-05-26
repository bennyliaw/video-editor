# 🎬 AI Video Editor — Powered by Claude Code

> Drop in a video. Claude watches it, decides what's interesting, and ships a polished short.

No API keys. No cloud processing. No manual editing. Claude Code is the AI brain.

---

## What it does

1. Extracts frames and transcribes audio locally (Whisper)
2. Claude views the frames and reads the transcript — reasoning about what's worth keeping
3. Designs a multi-segment edit: which parts to keep, at what speed, with what effects
4. Runs MoviePy + FFmpeg to assemble, grade, caption, and score the final video
5. Delivers a ready-to-share `.mp4`

---

## The agentic process

This project is a showcase of **Claude Code as an autonomous AI collaborator** — not a wrapper around an API, but Claude itself doing the creative reasoning.

### How it works

Claude Code (authenticated via Claude.ai Pro) reads CLAUDE.md as its operating instructions, then executes the full pipeline autonomously:

- Views extracted frames as images
- Reads the timestamped Whisper transcript
- Reasons about pacing, mood, and story
- Writes `analysis.json` with its editorial decisions
- Runs the Python scripts to execute those decisions

No Anthropic API key is needed. Claude Code *is* the intelligence.

### How it evolved

The pipeline started simple — trim to the best 25 seconds, apply a vignette and warm grade. Through several rounds of agentic iteration, it grew into something richer:

| Started with (`CLAUDE_v1_initial.md`) | Evolved to (`CLAUDE.md`) |
|--------------------------------------|--------------------------|
| Single fixed clip (start → end) | Multi-segment speed ramps (1x to 25x) |
| Basic warm grade + vignette | Color grade + brightness boost |
| `TextClip` captions | Pillow-rendered captions (emoji, rounded bg) |
| No music | numpy-synthesized upbeat BGM |
| No stills | Opening/closing still photo cards |
| MoviePy 1.x API | MoviePy 2.x API throughout |

The v1 instruction files (`CLAUDE_v1_initial.md`, `PROJECT_v1_initial.md`) are preserved in the repo to show the starting point.

---

## Demo

**Bed-in-a-box unboxing** — a 116-second video of unpacking a mattress was edited into a punchy ~30-second clip with:
- 6 speed-ramped segments (1x for the reveal, up to 25x for setup)
- 2 opening still photos + 1 closing still
- A "SUSHI ROLL" sticker overlay for the rolled-up mattress
- 4 captions: setup joke → snip snip → IT'S EXPANDING!!! → punchline
- Auto-generated cheerful BGM

Claude's reasoning: *"The reveal moment (seconds 22–50) is the hero — kept at 2.5x to feel energetic but readable. Setup and aftermath compressed hard. Captions drive the comedy arc."*

---

## How to use

**Prerequisites**
- Python 3.13+
- [FFmpeg](https://ffmpeg.org/download.html) on your PATH
- [uv](https://docs.astral.sh/uv/) for package management

**Setup**
```bash
uv sync
```

**Run**
1. Drop your video (and optional still photos) into `input/`
2. Open Claude Code in this directory
3. Say: `Read CLAUDE.md, then run the full video editing pipeline on the video in input/`
4. Claude takes it from there — check `output/final_edit.mp4` when done

---

## Tech stack

| Tool | Role |
|------|------|
| Claude Code (claude.ai Pro) | AI brain — all creative decisions |
| openai-whisper | Local speech-to-text |
| MoviePy 2.x | Video editing & compositing |
| FFmpeg | Encode/decode engine |
| Pillow | Caption rendering, still image handling |
| NumPy | Image effects & BGM audio synthesis |
| uv | Dependency management |

---

## Architecture

```
input/video.mp4 + input/*.jpg (optional stills)
      │
      ▼
02_extract.py    → frames/ + audio/audio.mp3
      │
      ▼
03_transcribe.py → audio/transcript.json
      │
      ▼
Claude Code      → analysis.json  (segments, captions, effects)
      │
      ▼
04_edit.py       → output/final_edit.mp4
```

---

## Notes

- Captions use Windows system fonts (`seguiemj.ttf`, `arialbd.ttf`). On macOS/Linux, update the font paths in `scripts/04_edit.py`.
- Whisper downloads the `base` model (~150MB) on first run.
- All processing is local — your videos never leave your machine.

---

*Built with [Claude Code](https://claude.ai/code) — May 2026*
