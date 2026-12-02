#!/usr/bin/env python3
"""Transcribe an audio/video file to a timestamped Markdown transcript."""
import argparse, os, subprocess, sys


def ensure_deps():
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        print("Installing faster-whisper (first run only)...", file=sys.stderr)
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "faster-whisper"])


def ts(sec):
    h, rem = divmod(int(sec), 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--model", default="small", help="tiny|base|small|medium|large-v3")
    p.add_argument("--language", default=None, help="e.g. en; default auto-detect")
    p.add_argument("--out", default=None, help="output path (default <file>.transcript.md)")
    a = p.parse_args()

    if not os.path.isfile(a.file):
        sys.exit(f"File not found: {a.file}")
    ensure_deps()
    from faster_whisper import WhisperModel

    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    # Decode with ffmpeg (handles WhatsApp .ogg/.opus, video, etc.) to 16 kHz mono float32
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", a.file,
                          "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    segments, info = model.transcribe(audio, language=a.language, vad_filter=True)

    lines = [f"# Transcript: {os.path.basename(a.file)}", "",
             f"- Language: {info.language} ({info.language_probability:.0%})",
             f"- Duration: {ts(info.duration)}", f"- Model: {a.model}", ""]
    for seg in segments:
        line = f"[{ts(seg.start)}] {seg.text.strip()}"
        lines.append(line)
        print(line, flush=True)

    out = a.out or a.file + ".transcript.md"
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\nSaved: {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
