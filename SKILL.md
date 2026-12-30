---
name: kurzgesagt-video-creator
description: >-
  Fast, token-efficient creator for 9:16 vertical HD (1080x1920) Kurzgesagt-style
  animated educational and explainer videos with natural Multilingual Neural
  voiceover (Edge TTS), calm ambient music, minimal text (no wall-to-wall captions),
  reusable SVG components, and 4-worker parallel MP4 rendering. Use when the user
  asks to create an educational short or explainer video.
---

# Kurzgesagt Video Creator (Optimized)

Create 9:16 vertical HD (`1080×1920`, 24 fps) Kurzgesagt-style educational videos with **minimum token spend** and **fast local rendering**.

## Token & Speed Optimization Rules
1. **Reuse `templates/kurzgesagt_kit.js` (When Relevant)**: Never rewrite common easing math, pill badges, or glow boilerplate from scratch. Import `kurzgesagt_kit.js` as a shortcut, and **always choose characters, props, and visual metaphors directly relevant to the script's topic** (e.g., humans, doctors, diplomats, globes, organs, ships, or birds—never force birds when another subject fits better).
2. **One-Shot Build (`scripts/build_video.py`)**: Run a single command to generate TTS + VTT, synthesize ambient music, render frames across 4 parallel Chrome workers, and encode the MP4.
3. **Instant Audio Swaps (`--audio-only`)**: When changing voices or music volume, never re-render PNG frames—re-mux with `-c:v copy` in ~1 second.
4. **Minimal Text & Safe Padding Inside Shapes**:
   - Do **not** caption every spoken word. Only show short, high-impact Kurzgesagt floating labels/numbers (2–5 words max).
   - **Text Inside Shapes Rule**: Always leave generous breathing room (**at least 16–20px** of clear inner padding in the `360×640` viewBox) so text **never touches or crowds** a circle, pill, or box border. Inside circles, remember the available width narrows sharply near the top and bottom—place labels *underneath* the circle (or use a wider pill) instead of squeezing long words inside a circle.
5. **Lock Natural Voice Defaults Upfront**: Default to Kurzgesagt style, **`en-US-AndrewNeural`** (or `en-US-BrianMultilingualNeural` / `en-US-AvaMultilingualNeural` as fallbacks—avoid older robotic voices like `GuyNeural`), and calm low-passed ambient chords at `volume=0.20` with a 2.5s fade-out.
6. **High-Retention Visual Pacing (No Hanging on One Scene)**:
   - **Never hang on the same graphic or character pose for multiple sentences.**
   - Trigger a **new visual beat, scene cut, camera zoom/pan, prop interaction, or character action every 3–5 seconds** (roughly every sentence) so what's on screen constantly evolves to match what the narrator is saying.
   - Use sub-beats within longer sections (e.g., character reacting → zooming into a diagram → prop animating in → lighting/palette shift) to keep viewers engaged.

## Workflow
1. **Research & Plan (1 Turn)**:
   - Ground facts in reputable sources / peer-reviewed papers. For current events or sensitive topics, attribute viewpoints to named sources early and present all major perspectives neutrally.
   - Share a concise TL;DR, scene-by-scene visual beats, script (~145–150 wpm), and sources.
2. **Generate Audio + Timestamps**:
   - Write `script.txt` and run:
     ```powershell
     python scripts/build_video.py --step audio --dir . --voice en-US-BrianMultilingualNeural
     ```
   - Read `vo.vtt` to lock exact scene transition timestamps and total duration (`last_ts + 2.0s`).
3. **Author Compact `stage.html`**:
   - Include `templates/kurzgesagt_kit.js` and animate expressive Kurzgesagt characters/diagrams for every beat (no static text-box walls, zero overflowing text).
4. **Render & Encode (1 Command)**:
   ```powershell
   python scripts/build_video.py --step render --dir . --duration 120
   ```
5. **Swap Voice Without Re-Rendering (Optional)**:
   ```powershell
   python scripts/build_video.py --step audio-swap --dir . --voice en-US-AvaMultilingualNeural
   ```

## TikTok Retention & Description Playbook
- **Beat the Skip Score (0:00–0:02)**: Start with immediate motion (no slow fade-ins) and one bold 2–4 word visual hook so viewers scrolling **on mute** still stop.
- **Open Loop**: Tease a payoff early (e.g., *"and taking too much can backfire—here's the exact limit"*) to boost completion rate.
- **Muted-Viewer Anchors**: Skip wall-to-wall captions, but keep key numbers/takeaways visible as clean padded Kurzgesagt labels (`600 IU`, `4,000 IU MAX`, `DAILY ✓`).
- **Comment & Follow CTA**: End the script with a specific, low-friction question and a reason to follow (*"What topic should I break down next?"*).
- **Always Deliver a TikTok Description** alongside the finished `.mp4` using this structure:
  1. **Line 1 (Hook before `...more`):** 1 punchy curiosity-gap sentence.
  2. **Quick Value / Bullets:** 2–4 scannable key takeaways (encourages saves).
  3. **Comment Prompt:** A specific, easy-to-answer question to drive comments.
  4. **Sources:** Brief citation line (builds trust).
  5. **Hashtags:** 4–6 relevant, non-spammy tags.
