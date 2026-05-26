# 🎬 AI Video Editor — Project Brief

## Background

This project was designed in collaboration with Claude (claude.ai) to create
a fully local, agentic video editing pipeline. No subscriptions or API keys
are required at runtime — Claude Code itself serves as the AI reasoning layer.

---

## Goal

Given a raw video of ~2 minutes, automatically produce a ~25-second highlight
clip with tasteful effects, suitable for sharing with family.

---

## Architecture

```
input/video.mp4
      │
      ▼
[02_extract.py]         FFmpeg — frames every 3s + audio track
      │
      ▼
[03_transcribe.py]      Whisper (local) — timestamped transcript
      │
      ▼
[Claude Code — YOU]     View frames + read transcript
                        → Pick best 25 seconds
                        → Choose effects for the mood
                        → Write analysis.json
      │
      ▼
[04_edit.py]            MoviePy — trim + apply effects
      │
      ▼
output/final_edit.mp4   ✨ Ready to share
```

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.9+ | All scripting |
| FFmpeg | Video/audio extraction & final encode |
| openai-whisper | Local speech-to-text (no internet) |
| MoviePy | Video editing & effects |
| Pillow | Frame image processing |
| NumPy | Array ops for image effects |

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
MoviePy is more Pythonic for effects layering. FFmpeg handles the heavy
encode/decode work underneath anyway.

---

## Success Criteria

- [ ] Script runs end-to-end without manual intervention
- [ ] Output is ~25 seconds (20–30s acceptable)
- [ ] Effects match the video's emotional tone
- [ ] Output file plays on iPhone/Android without conversion
- [ ] Claude Code explains its creative choices to the user

---

## Known Limitations

- Whisper `base` model may struggle with heavy accents or noisy audio
  → Upgrade to `small` or `medium` model if needed (slower but more accurate)
- MoviePy can be slow for HD video
  → Consider downscaling to 1080p before processing if needed
- First run will download the Whisper model (~150MB, one-time)

---

## Future Enhancements (nice to have)

- Add background music selection based on mood
- Generate a title card at the start
- Support batch processing of multiple videos
- Add a preview mode before final render

---

*Brief generated with Claude (claude.ai) — May 2026*
