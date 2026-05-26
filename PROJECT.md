# 🎬 AI Video Editor — Project Brief

## Background

This project was designed in collaboration with Claude Code to create
a fully local, agentic video editing pipeline. No subscriptions or API keys
are required at runtime — Claude Code itself serves as the AI reasoning layer,
viewing frames and transcripts directly and making all creative decisions.

The pipeline evolved through several iterations of agentic collaboration. The original
brief is preserved in `PROJECT_v1_initial.md`. This document reflects the current state.

---

## Goal

Given a raw video (up to ~2 minutes) and optional still photos, automatically produce
a polished short video with tasteful pacing and effects, suitable for sharing with family.
Output duration is driven by pacing choices (typically 20–40 seconds).

---

## Architecture

```
input/video.mp4 + input/*.jpg (optional still photos)
      │
      ▼
[02_extract.py]     FFmpeg — frames every 3s + full audio track
      │
      ▼
[03_transcribe.py]  Whisper (local) — timestamped transcript
      │
      ▼
[Claude Code — YOU] View frames + read transcript
                    → Design segments with speed multipliers
                    → Choose opening/closing stills
                    → Select effects for the mood
                    → Write analysis.json
      │
      ▼
[04_edit.py]        MoviePy 2.x — speed ramps, stills, captions,
                    BGM synthesis, color grade, fade in/out
      │
      ▼
output/final_edit.mp4   ✨ Ready to share
```

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.13+ | All scripting |
| FFmpeg | Video/audio extraction & final encode |
| openai-whisper | Local speech-to-text (no internet) |
| MoviePy 2.x | Video editing, speed ramps, compositing |
| Pillow | Caption rendering, still image processing |
| NumPy | Array ops for image effects & BGM synthesis |
| wave (stdlib) | WAV file writing for BGM generation |
| imageio / imageio-ffmpeg | MoviePy 2.x I/O backend |
| uv | Dependency & environment management |

---

## Authentication

- **Claude Code CLI**: Authenticated via Claude.ai Pro subscription (browser login)
- **No Anthropic API key needed** — Claude Code is the intelligence
- **Whisper**: Runs 100% locally, no API, no cost

---

## Design Decisions

### Why no API calls?
The user has a Claude.ai Pro subscription, not separate API credits.
Claude Code (authenticated via Pro) acts as the AI brain directly —
reading frames and transcripts, then reasoning about the best edit.

### Why Whisper locally?
Avoids any data privacy concern with family videos. Everything stays on device.

### Why MoviePy over pure FFmpeg?
MoviePy is more Pythonic for effects layering and compositing. FFmpeg handles the heavy
encode/decode work underneath. MoviePy 2.x API is used throughout (`subclipped`, `image_transform`,
`with_speed_scaled`, `with_effects`).

### Why numpy-synthesized BGM?
Eliminates any licensing or copyright concern with background music. The generator
produces a cheerful upbeat melody tuned to the video's duration — no external audio files needed.

### Why Pillow captions instead of MoviePy TextClip?
`TextClip` requires ImageMagick and has fragile font/emoji support on Windows.
Pillow renders directly to RGBA arrays with full emoji support via Windows system fonts.

---

## Success Criteria

- [x] Script runs end-to-end without manual intervention
- [x] Output duration driven by pacing choices (typically 20–40s)
- [x] Effects match the video's emotional tone
- [x] Output file plays on iPhone/Android without conversion
- [x] Claude Code explains its creative choices to the user
- [x] Background music generated automatically to match duration

---

## Known Limitations

- Whisper `base` model may struggle with heavy accents or noisy audio
  → Upgrade to `small` or `medium` model if needed (slower but more accurate)
- Caption fonts rely on Windows system fonts (`seguiemj.ttf`, `arialbd.ttf`)
  → On macOS/Linux, update font paths in `04_edit.py` to local TTF paths
- MoviePy 2.x can be slow for HD video
  → Consider downscaling to 1080p before processing if needed
- First run will download the Whisper model (~150MB, one-time)

---

## Implemented Features

- Variable-speed multi-segment editing (speed ramps from 1x to 25x)
- Still photo bookend cards (opening and/or closing)
- Pillow-rendered captions with emoji support and rounded backgrounds
- numpy-synthesized upbeat BGM (no external music files)
- Warm color grade + brightness boost
- Fade in/out
- Themed overlays (e.g. sushi sticker for unboxing content)

## Future Enhancements (nice to have)

- Support batch processing of multiple videos
- Add a preview mode before final render
- Detect scene cuts automatically for smarter segment boundaries
- Cross-platform font discovery (macOS/Linux)

---

*Brief evolved through agentic collaboration with Claude Code — May 2026*
*Original brief: see `PROJECT_v1_initial.md`*
