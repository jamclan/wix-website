---
name: listen
description: Listen to an audio or video recording (voice memo, podcast, Zoom/Meet call, WhatsApp voice note, client call, workshop) by transcribing it to text, then summarise, pull actions, or repurpose it. Use whenever the user shares or points to an audio/video file (.mp3, .m4a, .wav, .ogg, .opus, .aac, .flac, .mp4, .mov, .webm) or says "listen to this", "watch this", "transcribe", "what did they say", "summarise this recording".
---

# Listen — transcribe and understand recordings

Claude can't hear audio directly. This skill converts the recording to a
timestamped transcript with Whisper (runs locally, no API key), then Claude
reads the transcript and does the actual work.

## Steps

1. **Find the file.** Use the path the user gave. If they attached it in chat,
   look in the working directory and uploads. If it's a Google Drive link, download
   it with the Drive connector first. Ask only if you genuinely can't find it.

2. **Transcribe.**
   ```bash
   python3 .claude/skills/listen/scripts/transcribe.py "<file>"
   ```
   - Writes `<file>.transcript.md` (timestamped) next to the audio and prints it.
   - Options: `--model small` (default, good balance) · `--model medium` for
     noisy audio or strong accents · `--model base` for speed on long files ·
     `--language en` to skip auto-detect.
   - First run installs `faster-whisper` and downloads the model (needs network
     access to `huggingface.co`). If that host is blocked, tell the user it must be
     allowed in the environment's network settings.
   - Video files and WhatsApp voice notes (.ogg/.opus) work — ffmpeg decodes them.

3. **Understand and deliver.** Read the full transcript, then give what the user
   asked for. If they didn't say, default to:
   - **Summary** — 3–5 bullets, answer-first
   - **Key decisions / insights**
   - **Action items** — who, what, by when
   - **Notable quotes** — with timestamps (great for content repurposing)

   For content requests, hand the transcript to the relevant content skill
   (e.g. `content-repurposer`, `content-week`, `caption-writer`).

## Notes
- Keep transcripts private — don't paste them into external services.
- Long recordings (60+ min) on CPU take a while; run in the background and say so.
- Speaker labels aren't automatic; infer speakers from context when obvious and
  mark them as inferred.
