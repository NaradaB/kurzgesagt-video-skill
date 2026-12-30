# Kurzgesagt Video Creator Skill

A fast, token-efficient agent skill for creating **9:16 vertical HD (`1080×1920`) Kurzgesagt-style educational & explainer videos** locally with zero video-generation API costs.

## Why It's Faster & Cheaper (Token-Optimized)
- **Reusable SVG Component Kit (`templates/kurzgesagt_kit.js`)**: Cuts LLM output tokens by ~75–85% by reusing Kurzgesagt birds, badges, and easing helpers instead of rewriting raw SVG boilerplate every video.
- **One-Shot Build CLI (`scripts/build_video.py`)**: Runs neural TTS (`edge-tts`), calm ambient music synthesis, 4-worker parallel Playwright Chrome rendering (24 fps), and FFmpeg encoding in one command.
- **1-Second Voice Swaps (`--step audio-swap`)**: Re-muxes a new voiceover with `-c:v copy` without re-rendering a single video frame.
- **Minimal Text**: No wall-to-wall captions—only clean, padded Kurzgesagt labels.

## Quick Usage
```powershell
# 1. Generate natural multilingual neural voiceover + VTT timestamps
python scripts/build_video.py --step audio --dir . --voice en-US-BrianMultilingualNeural

# 2. Render 4-worker parallel frames + encode final MP4
python scripts/build_video.py --step render --dir . --duration 120

# 3. Swap voiceover in 1 second without re-rendering frames
python scripts/build_video.py --step audio-swap --dir . --voice en-US-AvaMultilingualNeural --duration 120
```
