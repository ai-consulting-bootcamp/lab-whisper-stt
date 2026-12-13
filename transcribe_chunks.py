
import os
import json
import time
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# Load API key
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

chunks_dir = Path("chunks")
output_dir = Path("output")
output_dir.mkdir(exist_ok=True)

# Get audio chunks
chunk_files = sorted(chunks_dir.glob("chunk_*.mp3"))

if not chunk_files:
    raise FileNotFoundError("No audio chunks found")

all_segments = []

# Each chunk starts at a known offset
CHUNK_LENGTH_SECONDS = 600

print("Starting chunk transcription...", flush=True)

for index, chunk_file in enumerate(chunk_files):

    offset = index * CHUNK_LENGTH_SECONDS

    print(f"\nProcessing {chunk_file.name}...", flush=True)

    with open(chunk_file, "rb") as audio_file:

        result = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="verbose_json",
            timestamp_granularities=["segment"]
        )

    for segment in result.segments:

        all_segments.append({
            "start": round(segment.start + offset, 2),
            "end": round(segment.end + offset, 2),
            "text": segment.text.strip()
        })

    print(f"Chunk {index + 1} completed!", flush=True)

    time.sleep(1)

# Save JSON
json_path = output_dir / "timestamped_transcription.json"

json_path.write_text(
    json.dumps(all_segments, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

# Save readable TXT
txt_path = output_dir / "timestamped_transcription.txt"

with open(txt_path, "w", encoding="utf-8") as file:

    for segment in all_segments:

        file.write(
            f"[{segment['start']:.2f}s - "
            f"{segment['end']:.2f}s] "
            f"{segment['text']}\n"
        )

print("\nAll chunks transcribed successfully!")
print(f"Segments: {len(all_segments)}")
print(f"JSON saved: {json_path}")
print(f"TXT saved: {txt_path}")
