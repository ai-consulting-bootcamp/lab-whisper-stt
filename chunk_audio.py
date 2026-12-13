
from pydub import AudioSegment
from pathlib import Path

print("Starting audio chunking...", flush=True)

# Configuration
AUDIO_FILE = Path("audio/meeting_sample.mp3")
CHUNK_LENGTH_MINUTES = 10

# Check audio
if not AUDIO_FILE.exists():
    raise FileNotFoundError(f"Audio not found: {AUDIO_FILE}")

# Load audio
print("Loading audio...", flush=True)

audio = AudioSegment.from_file(AUDIO_FILE)

print(f"Audio duration: {len(audio)/1000:.2f} seconds")

# Create output directory
chunks_dir = Path("chunks")
chunks_dir.mkdir(exist_ok=True)

# Calculate chunk size
chunk_length = CHUNK_LENGTH_MINUTES * 60 * 1000

# Split audio
chunk_number = 0

for start in range(0, len(audio), chunk_length):

    end = min(start + chunk_length, len(audio))

    chunk = audio[start:end]

    chunk_number += 1

    chunk_name = chunks_dir / f"chunk_{chunk_number:03d}.mp3"

    chunk.export(chunk_name, format="mp3")

    print(f"Created: {chunk_name}", flush=True)

    print(
        f"Start: {start/1000:.2f}s | "
        f"End: {end/1000:.2f}s",
        flush=True
    )

print(f"\nTotal chunks created: {chunk_number}", flush=True)
