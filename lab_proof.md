# Lab Proof: Whisper STT Implementation

## 1. Lab Goal and Changed Artifacts
The goal is to build an OpenAI Whisper Speech-to-Text (STT) pipeline in Python that inspects audio, compares unprompted vs. prompted transcription, chunks longer recordings, adjusts segment timestamps by chunk offset, and exports transcripts to `.txt`, `.srt`, and `.json`.

Supporting files in this directory:
- [WhisperSTT.ipynb](WhisperSTT.ipynb) — Main implementation notebook covering Steps 1–8 (all 8 cells executed).
- [Arthur.mp3](Arthur.mp3) — Input sample audio file (`228.36s`, `3.05 MB`).
- [outputs/arthur_transcript.txt](outputs/arthur_transcript.txt) — Final human-readable timestamped transcript (35 segments, 3,658 bytes).
- [outputs/arthur_transcript.srt](outputs/arthur_transcript.srt) — Final SubRip subtitle export (4,069 bytes).
- [outputs/arthur_transcript.json](outputs/arthur_transcript.json) — Final structured JSON export with metadata and segments (9,264 bytes).
- [outputs/short_unprompted.txt](outputs/short_unprompted.txt) & [outputs/short_prompted.txt](outputs/short_prompted.txt) — 60s unguided vs. guided comparison outputs.
- [.gitignore](.gitignore) — Excludes `.env`, `chunks/`, `Arthur_short.mp3`, and cache files from Git.
- [stt.ipynb](stt.ipynb) — Original starter notebook (kept untouched as reference).

---

## 2. Input / Run and Evidence Produced
**Input:** `Arthur.mp3` (`228.36s`, `44100 Hz`, `2` channels, `3.05 MB`) processed in [WhisperSTT.ipynb](WhisperSTT.ipynb).

**Observed output across the pipeline:**
- **Step 2 (Inspect):** `Duration: 228.36s (3.81 min) | File size: 3.05 MB (Whisper limit: 25.00 MB)`
- **Steps 3–5 (Unguided vs. Guided on first 60s):**
  - Unprompted: `786` chars; Prompted: `783` chars (`Exact match? False` — punctuation/comma differences such as `"Once upon a time, there was"` vs. `"Once upon a time there was"`).
- **Step 6 (Chunking):** Split into 4 chunks (`chunk_000.mp3` `+0.0s`, `chunk_001.mp3` `+60.0s`, `chunk_002.mp3` `+120.0s`, `chunk_003.mp3` `+180.0s` of `48.36s`).
- **Step 7 (Offset Timestamps):** Collected `35` timestamped segments using `verbose_json` and `offset_sec + seg.start/end`.

---

## 3. Final Output
All 8 steps completed and exported to:
- [outputs/arthur_transcript.txt](outputs/arthur_transcript.txt) (`[00:00:00 - 00:00:06] The story of Arthur the Rat...`)
- [outputs/arthur_transcript.srt](outputs/arthur_transcript.srt) (`1\n00:00:00,000 --> 00:00:06,340\n...`)
- [outputs/arthur_transcript.json](outputs/arthur_transcript.json) (`35` segments + metadata)

---

## 4. Failure / Limitation Hit
1. **Missing `ffprobe` (`FileNotFoundError`):** `pydub` initially failed with `FileNotFoundError: [Errno 2] No such file or directory: 'ffprobe'`. Resolved by installing `ffmpeg` (`7.1.0`) into `bootcamp-env` (`conda install -n bootcamp-env -c conda-forge ffmpeg -y`) and prepending `Path(sys.executable).parent` to `PATH` when `shutil.which("ffmpeg")` is `None`.
2. **Hard-cut chunk boundary:** Fixed 60-second slicing can split mid-sentence (e.g., segment 10 ends at `00:01:01` while segment 11 starts at `00:01:00` because Whisper rounds/extends segment ends slightly past 60s).
3. **Initial `429 RateLimitError`:** Resolved by updating `.env` with a funded OpenAI API key.

---

## 5. Reusable Rule for Next Lab
Verify system binaries (`ffmpeg`/`ffprobe`) and run a 1-call API smoke test before executing multi-chunk pipelines, and use `load_dotenv(Path(".env"), override=True)` with `.gitignore` so secrets load reliably without being committed.
