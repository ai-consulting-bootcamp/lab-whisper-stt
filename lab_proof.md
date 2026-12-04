# Lab Proof - Whisper STT Implementation

## Code & Workflow
- Python Notebook: [STT Notebook](stt.ipynb)
* Workflow:
  Setup → [Audio File](`audio_sample.mp3`) → Audio Chunking → In-Memory Transcription → Offset Timestamps & Export
* Artifacts / Output Files:
  * [Transctipt as JSON](transcript_timestamps.txt) 
  * [Transcript as SRT](transcript_timestamps.srt) 
  * [Transcript as TXT](transcript_timestamps.json)

## Run & Query Details
### Input
```
chunk_size = 30 * 1000  # 30 seconds per chunk (in ms)
chunks = [audio[i : i + chunk_size] for i in range(0, len(audio), chunk_size)]

all_transcripts = []
for i, chunk in enumerate(chunks):
  buffer = io.BytesIO()
  chunk.export(buffer, format="mp3")
  buffer.seek(0)
  buffer.name = f"chunk_{i}.mp3"

  transcript = client.audio.transcriptions.create(
      model="whisper-1", file=buffer
  )
  all_transcripts.append(transcript.text)
```

```
import json

def format_srt_timestamp(seconds: float) -> str: # Transforms seconds in SRT format
  total_ms = max(0, int(round(seconds * 1000)))
  hours = total_ms // 3_600_000
  total_ms %= 3_600_000
  minutes = total_ms // 60_000
  total_ms %= 60_000
  secs = total_ms // 1_000
  millis = total_ms % 1_000
  return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

# Human-readable format with timestamps -> .txt
readable_lines = [
    f"[{seg['start']:.2f}s - {seg['end']:.2f}s] {seg['text']}"
    for seg in offset_segments
]
readable_transcript = "\n".join(readable_lines)

with open("transcript_timestamps.txt", "w", encoding="utf-8") as f:
  f.write(readable_transcript)

# Export to SRT (subtitle) format -> .srt
srt_entries = []
for idx, seg in enumerate(offset_segments, start=1):
  start_srt = format_srt_timestamp(seg["start"])
  end_srt = format_srt_timestamp(seg["end"])
  srt_entries.append(f"{idx}\n{start_srt} --> {end_srt}\n{seg['text']}\n")

with open("transcript_timestamps.srt", "w", encoding="utf-8") as f:
  f.write("\n".join(srt_entries))

# 3. Export to JSON -> .json
json_data = {
    "total_segments": len(offset_segments),
    "segments": [
        {
            "id": idx,
            "start": round(seg["start"], 2),
            "end": round(seg["end"], 2),
            "text": seg["text"],
        }
        for idx, seg in enumerate(offset_segments, start=1)
    ],
}

with open("transcript_timestamps.json", "w", encoding="utf-8") as f:
  json.dump(json_data, f, indent=2, ensure_ascii=False)

# Checkpoint
export_files = [
    "transcript_timestamps.txt",
    "transcript_timestamps.srt",
    "transcript_timestamps.json",
]

for filename in export_files:
  with open(filename, "r", encoding="utf-8") as f:
    content = f.read()
  print(f"✅ {filename} ({len(content)} Zeichen)")
  print(content[:200] + ("..." if len(content) > 200 else ""))
  print("-" * 40)
  )
```

### Evidence Produced
- Split the ~102-second audio (audio_sample.mp3) cleanly into 4 chunks (30s each, with the final chunk covering the remaining ~12 seconds)
- Transcribed each chunk in-memory using io.BytesIO(), chunk.export(buffer, format="mp3"), and whisper-1 without writing temporary chunk files to disk
- Generated and verified readable output files: transcript_timestamps.txt, transcript_timestamps.srt, and transcript_timestamps.json

### Final Output
- Combined chunk transcriptions with chunk-offset timestamps (e.g., [0s - 30s], [30s - 60s], [60s - 90s], [90s - 102s]) and exported to transcript_with_timestamps.txt
- Continuous segment-level timestamps across the full audio recording ([start - end] text) exported into human-readable text (.txt), subtitle format (HH:MM:SS,mmm --> HH:MM:SS,mmm in .srt), and structured metadata/segments (.json)

## Failure or Limitation Hit
- Initially tested a tuple-based approach storing start_ms and end_ms alongside each chunk, then removed it in favor of the concise list-comprehension chunks list
- Encountered temporary AttributeErrors during iteration ('tuple' object has no attribute 'export' from an earlier 8-item chunks variable in memory, and 'AudioSegment' object has no attribute 'write' from using .write() instead of .export()) before re-running Step 6 fresh and exporting with .export(buffer, format="mp3")