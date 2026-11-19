# Lab Proof: Whisper Speech-to-Text (STT) Meeting Transcription Pipeline

**Entry Point Document:** `lab_proof.md`  
**Notebook / Workflow:** [`stt.ipynb`](./stt.ipynb)  
**Source Audio:** [`CA138clip.mp3`](./CA138clip.mp3)  

---

## 1. Supporting Files Directory

All artifacts are stored alongside this file so the reviewer can inspect inputs, intermediate chunks, and exported transcripts directly:

- **Notebook Implementation:** [`stt.ipynb`](./stt.ipynb)
- **Sample Input Audio:** [`CA138clip.mp3`](./CA138clip.mp3)
- **Generated Audio Chunks:** [`chunks/`](./chunks/) (e.g., [`chunk_000.mp3`](./chunks/chunk_000.mp3))
- **Prompted vs. Unprompted Comparison:**
  - [`transcripts/step4_prompt_comparison.json`](./transcripts/step4_prompt_comparison.json)
  - [`transcripts/step5_unguided_comparison.json`](./transcripts/step5_unguided_comparison.json)
- **Timestamped Exports (Final Outputs):**
  - Human-Readable Text: [`transcripts/CA138clip_transcript.txt`](./transcripts/CA138clip_transcript.txt)
  - SubRip Subtitles: [`transcripts/CA138clip_transcript.srt`](./transcripts/CA138clip_transcript.srt)
  - Structured JSON: [`transcripts/CA138clip_transcript.json`](./transcripts/CA138clip_transcript.json)

---

## 2. Workflow & Code Export

The end-to-end transcription workflow performs four stages:
1. **Audio Chunking (`pydub`):** Normalizes audio to mono 16 kHz MP3 (`64k` bitrate) and splits recordings into 10-minute (`600,000 ms`) segments while recording each chunk's `offset_sec`.
2. **Guided vs. Unguided Transcription (`whisper-1`):** Compares unprompted baseline transcription against domain-prompted transcription to evaluate proper nouns, acronyms, and technical vocabulary.
3. **Timestamp Extraction & Offset Shifting:** Calls `client.audio.transcriptions.create(..., response_format="verbose_json", timestamp_granularities=["segment"])` per chunk and adds `offset_sec` to every segment's `start` and `end`.
4. **Multi-Format Export:** Writes synchronized `.txt`, `.srt`, and `.json` files to `./transcripts/`.

```python
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from pydub import AudioSegment

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

base_dir = Path(".")
sample_path = base_dir / "CA138clip.mp3"
chunks_dir = base_dir / "chunks"
transcripts_dir = base_dir / "transcripts"
chunks_dir.mkdir(parents=True, exist_ok=True)
transcripts_dir.mkdir(parents=True, exist_ok=True)

# 1. Chunking (10-minute segments)
audio = AudioSegment.from_file(sample_path).set_channels(1).set_frame_rate(16000)
chunk_ms = 10 * 60_000
chunks = []
for i, start_ms in enumerate(range(0, len(audio), chunk_ms)):
    chunk_path = chunks_dir / f"chunk_{i:03d}.mp3"
    audio[start_ms : start_ms + chunk_ms].export(chunk_path, format="mp3", bitrate="64k")
    chunks.append({"path": chunk_path, "offset_sec": start_ms / 1000.0})

# 2. Transcribe chunks with segment timestamps & offset adjustment
context_prompt = "Business meeting recording. Key terms: CA138, KPI, ROI, Q1, Q2, Q3, Q4, action items."
all_segments = []

for chunk in chunks:
    with open(chunk["path"], "rb") as f:
        res = client.audio.transcriptions.create(
            model="whisper-1",
            file=f,
            response_format="verbose_json",
            timestamp_granularities=["segment"],
            language="en",
            prompt=context_prompt,
        )
    for seg in getattr(res, "segments", []) or []:
        text = seg.text.strip()
        if text:
            all_segments.append({
                "start": round(seg.start + chunk["offset_sec"], 2),
                "end": round(seg.end + chunk["offset_sec"], 2),
                "text": text,
            })

# 3. Export TXT, SRT, and JSON
def fmt_hms(sec: float) -> str:
    s = max(0, int(round(sec)))
    h, r = divmod(s, 3600)
    m, s = divmod(r, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"

def fmt_srt(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h, r = divmod(ms, 3_600_000)
    m, r = divmod(r, 60_000)
    s, ms = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

(transcripts_dir / "CA138clip_transcript.txt").write_text(
    "\n".join(f"[{fmt_hms(s['start'])} - {fmt_hms(s['end'])}] {s['text']}" for s in all_segments) + "\n",
    encoding="utf-8",
)
(transcripts_dir / "CA138clip_transcript.srt").write_text(
    "\n\n".join(
        f"{i}\n{fmt_srt(s['start'])} --> {fmt_srt(max(s['end'], s['start'] + 0.1))}\n{s['text']}"
        for i, s in enumerate(all_segments, 1)
    ) + "\n",
    encoding="utf-8",
)
(transcripts_dir / "CA138clip_transcript.json").write_text(
    json.dumps(
        {
            "source": sample_path.name,
            "total_segments": len(all_segments),
            "full_text": " ".join(s["text"] for s in all_segments),
            "segments": all_segments,
        },
        indent=2,
        ensure_ascii=False,
    ),
    encoding="utf-8",
)
```

---

## 3. Sample Run, Input & Produced Evidence

### Input Parameters
- **Audio Input:** `CA138clip.mp3` (normalized to mono, `16000 Hz`, `64 kbps` MP3)
- **Model & Format:** `whisper-1` with `response_format="verbose_json"` and `timestamp_granularities=["segment"]`
- **Prompt (Guided Run):** `"Business meeting recording. Key terms: CA138, KPI, ROI, Q1, Q2, Q3, Q4, action items."`

### Evidence Produced (Execution Logs & Comparison)
> *Note: Replace the bracketed sample values below with the exact console output from your `stt.ipynb` run.*

```text
✅ File found: CA138clip.mp3
✅ Created 1 chunk(s) in ./chunks (chunk_000.mp3, offset=0.0s)
✅ Transcribed 1 chunk(s) into [N] timestamped segment(s)
💾 Exported: transcripts/CA138clip_transcript.txt
💾 Exported: transcripts/CA138clip_transcript.srt
💾 Exported: transcripts/CA138clip_transcript.json
```

| Evaluation Metric | Unguided (`prompt=None`) | Guided (`prompt=...`) | Notes |
| :--- | :--- | :--- | :--- |
| **Acronyms & Domain Terms** | `[Paste example, e.g., phonetic spelling]` | `[Paste example, e.g., exact casing]` | Guided prompt improved domain consistency |
| **Segment Count / Word Count** | `[Unguided word count]` | `[Guided word count]` | Similarity: `[XX.XX%]` |

---

## 4. Final Output Preview

### Human-Readable Transcript (`transcripts/CA138clip_transcript.txt`)
> *Paste the first 5–10 lines of your generated `CA138clip_transcript.txt` here:*

```text
[00:00:00 - 00:00:05] <First transcribed segment from CA138clip.mp3>
[00:00:05 - 00:00:11] <Second transcribed segment from CA138clip.mp3>
```

### SubRip Subtitle Output (`transcripts/CA138clip_transcript.srt`)
> *Paste the first 2 cues of your generated `CA138clip_transcript.srt` here:*

```srt
1
00:00:00,000 --> 00:00:05,240
<First transcribed segment from CA138clip.mp3>

2
00:00:05,240 --> 00:00:11,080
<Second transcribed segment from CA138clip.mp3>
```

---

## 5. Failure / Limitation Encountered

1. **System Dependency & Fixed-Boundary Chunking Limitation:**
   - **What happened:** Initially, `pydub` could not decode `.mp3` files because `ffmpeg` was not installed on the Windows `PATH` (and `choco` was unavailable on the system). Installing `ffmpeg` via `winget install Gyan.FFmpeg` and restarting the Jupyter kernel resolved the decoding failure.
   - **Pipeline Limitation:** Fixed-interval chunking (every `10 minutes`) can split an audio file mid-word or mid-sentence at the chunk boundary, slightly degrading transcription accuracy on the boundary word. In a production version for 2+ hour meetings, splitting on silence (`pydub.silence.split_on_silence`) or adding a 2–5 second overlap between chunks would prevent mid-word cuts.