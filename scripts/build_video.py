import argparse
import concurrent.futures
import math
import shutil
import struct
import subprocess
import wave
from pathlib import Path
from playwright.sync_api import sync_playwright

def _find_chrome():
    for p in [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]:
        if Path(p).exists():
            return p
    return None  # Uses Playwright's bundled Chromium automatically


CHROME_PATH = _find_chrome()
EDGE_TTS = shutil.which("edge-tts") or r"C:\Users\narad\AppData\Local\Programs\Python\Python312\Scripts\edge-tts.exe"
FFMPEG = shutil.which("ffmpeg") or r"C:\Users\narad\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"


def generate_audio(work_dir: Path, voice: str, rate: str):
    script = work_dir / "script.txt"
    vo = work_dir / "vo.mp3"
    vtt = work_dir / "vo.vtt"
    subprocess.run([
        EDGE_TTS, "--voice", voice, f"--rate={rate}",
        "--file", str(script), "--write-media", str(vo), "--write-subtitles", str(vtt)
    ], check=True)
    print(f"Generated {vo} and {vtt}")


def generate_ambient_music(out_wav: Path, duration: float):
    sr = 24000
    n = int(sr * (duration + 4.0))
    chords = [
        [174.61, 220.00, 261.63, 329.63],
        [196.00, 246.94, 293.66, 329.63],
        [164.81, 196.00, 246.94, 293.66],
        [220.00, 261.63, 329.63, 392.00],
    ]
    samples = [0.0] * n
    t_cur, idx = 0.0, 0
    while t_cur < duration + 4.0:
        notes = chords[idx % len(chords)]
        i0, i1 = int(t_cur * sr), min(n, int((t_cur + 4.6) * sr))
        tot, att, rel = i1 - i0, int(0.8 * sr), int(1.0 * sr)
        for i in range(i0, i1):
            t = i / sr
            r = i - i0
            env = r / att if r < att else (max(0.0, (tot - r) / rel) if r > tot - rel else 1.0)
            val = sum(math.sin(2 * math.pi * f * t) * 0.88 + math.sin(4 * math.pi * f * t) * 0.08 for f in notes)
            samples[i] += (val / len(notes)) * env * 0.16
        t_cur += 4.0
        idx += 1

    prev = 0.0
    for i, s in enumerate(samples):
        prev += 0.15 * (s - prev)
        samples[i] = max(-0.95, min(0.95, prev))

    with wave.open(str(out_wav), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(b"".join(struct.pack("<h", int(s * 32767)) for s in samples))
    print(f"Generated {out_wav}")


def _render_chunk(args):
    html_uri, out_dir, fps, start_idx, end_idx = args
    with sync_playwright() as p:
        launch_kwargs = {"headless": True}
        if CHROME_PATH:
            launch_kwargs["executable_path"] = CHROME_PATH
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": 1080, "height": 1920, "device_scale_factor": 1})
        page.goto(html_uri)
        for i in range(start_idx, end_idx):
            page.evaluate(f"window.setTime({i / fps:.4f})")
            page.screenshot(path=str(Path(out_dir) / f"frame_{i:04d}.png"))
        browser.close()
    return end_idx - start_idx


def render_and_mux(work_dir: Path, duration: float, fps: int, workers: int):
    frames_dir = work_dir / "frames"
    frames_dir.mkdir(exist_ok=True)
    music_wav = work_dir / "music.wav"
    if not music_wav.exists():
        generate_ambient_music(music_wav, duration)

    total = int(duration * fps)
    chunk = total // workers
    html_uri = (work_dir / "stage.html").resolve().as_uri()
    ranges = [
        (html_uri, str(frames_dir), fps, w * chunk, total if w == workers - 1 else (w + 1) * chunk)
        for w in range(workers)
    ]
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        list(ex.map(_render_chunk, ranges))

    fade_st = max(0.0, duration - 2.5)
    out_mp4 = work_dir / "output.mp4"
    subprocess.run([
        FFMPEG, "-y", "-framerate", str(fps), "-i", str(frames_dir / "frame_%04d.png"),
        "-i", str(work_dir / "vo.mp3"), "-i", str(music_wav),
        "-filter_complex", f"[1:a]volume=1.0[vo];[2:a]volume=0.20,afade=t=out:st={fade_st:.1f}:d=2.5[bg];[vo][bg]amix=inputs=2:duration=longest[aout]",
        "-map", "0:v", "-map", "[aout]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-t", str(duration), str(out_mp4)
    ], check=True)
    print(f"DONE: {out_mp4}")


def swap_audio(work_dir: Path, voice: str, rate: str, duration: float):
    generate_audio(work_dir, voice, rate)
    fade_st = max(0.0, duration - 2.5)
    src_mp4 = work_dir / "output.mp4"
    new_mp4 = work_dir / "output_new_voice.mp4"
    subprocess.run([
        FFMPEG, "-y", "-i", str(src_mp4), "-i", str(work_dir / "vo.mp3"), "-i", str(work_dir / "music.wav"),
        "-filter_complex", f"[1:a]volume=1.0[vo];[2:a]volume=0.20,afade=t=out:st={fade_st:.1f}:d=2.5[bg];[vo][bg]amix=inputs=2:duration=longest[aout]",
        "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(duration), str(new_mp4)
    ], check=True)
    print(f"DONE (1-second audio swap): {new_mp4}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", choices=["audio", "render", "audio-swap"], required=True)
    ap.add_argument("--dir", type=Path, default=Path("."))
    ap.add_argument("--voice", default="en-US-AndrewNeural")
    ap.add_argument("--rate", default="-3%")
    ap.add_argument("--duration", type=float, default=60.0)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.step == "audio":
        generate_audio(a.dir, a.voice, a.rate)
    elif a.step == "render":
        render_and_mux(a.dir, a.duration, a.fps, a.workers)
    elif a.step == "audio-swap":
        swap_audio(a.dir, a.voice, a.rate, a.duration)
