
import json
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from pydub import AudioSegment

# Load API key
load_dotenv()
client = OpenAI()

# File paths
BASE_DIR = Path(__file__).parent
AUDIO_FILE = BASE_DIR / "Arthur.mp3"

# Settings
CHUNK_LENGTH_MS = 10 * 60 * 1000

# Context prompt for guided transcription
PROMPT = """
This audio is a reading of a short English text.
The title is Arthur the Rat.
Transcribe the spoken words accurately.
"""

# Check input file
if not AUDIO_FILE.exists():
    raise FileNotFoundError(f"Audio file not found: {AUDIO_FILE}")

# Load audio
audio = AudioSegment.from_file(AUDIO_FILE)

print("=" * 50)
print("WHISPER SPEECH-TO-TEXT IMPLEMENTATION")
print("=" * 50)
print(f"Audio duration: {len(audio) / 1000:.2f} seconds")

# Step 1: Basic transcription without chunking
print("\n1. BASIC TRANSCRIPTION")

with open(AUDIO_FILE, "rb") as audio_file:
    basic_result = client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file
    )

basic_text = basic_result.text

(BASE_DIR / "basic_transcription.txt").write_text(
    basic_text, encoding="utf-8"
)

print(basic_text)

# Step 2: Guided transcription with prompt
print("\n2. GUIDED TRANSCRIPTION")

with open(AUDIO_FILE, "rb") as audio_file:
    guided_result = client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file,
        prompt=PROMPT
    )

guided_text = guided_result.text

(BASE_DIR / "guided_transcription.txt").write_text(
    guided_text, encoding="utf-8"
)

print(guided_text)

# Step 3: Unguided transcription
print("\n3. UNGUIDED TRANSCRIPTION")

with open(AUDIO_FILE, "rb") as audio_file:
    unguided_result = client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file
    )

unguided_text = unguided_result.text

(BASE_DIR / "unguided_transcription.txt").write_text(
    unguided_text, encoding="utf-8"
)

print(unguided_text)

# Step 4: Compare guided and unguided results
print("\n4. COMPARISON")

print("\nGuided transcription:")
print(guided_text)

print("\nUnguided transcription:")
print(unguided_text)

# Step 5: Split audio into chunks
print("\n5. AUDIO CHUNKING")

chunks = []

for i in range(0, len(audio), CHUNK_LENGTH_MS):
    chunk = audio[i:i + CHUNK_LENGTH_MS]
    chunk_number = (i // CHUNK_LENGTH_MS) + 1

    chunk_path = BASE_DIR / f"chunk_{chunk_number}.mp3"
    chunk.export(chunk_path, format="mp3")

    chunks.append((chunk_path, i / 1000))

    print(f"Created {chunk_path.name}")

print(f"\nTotal chunks created: {len(chunks)}")

# Step 6: Transcribe chunks and adjust timestamps
print("\n6. CHUNK TRANSCRIPTION WITH TIMESTAMPS")

all_segments = []

for chunk_path, offset in chunks:
    print(f"Transcribing {chunk_path.name}...")

    with open(chunk_path, "rb") as audio_file:
        result = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="verbose_json"
        )

    for segment in result.segments:
        all_segments.append({
            "start": round(segment.start + offset, 3),
            "end": round(segment.end + offset, 3),
            "text": segment.text.strip()
        })

print(f"Total segments: {len(all_segments)}")

# Step 7: Export transcription with timestamps
print("\n7. EXPORTING RESULTS")

# Human-readable text format
readable_text = "\n".join(
    f"[{segment['start']:.2f}s - {segment['end']:.2f}s] "
    f"{segment['text']}"
    for segment in all_segments
)

(BASE_DIR / "transcription_readable.txt").write_text(
    readable_text, encoding="utf-8"
)

# Combined chunk transcription
(BASE_DIR / "chunked_transcription.txt").write_text(
    "\n".join(segment["text"] for segment in all_segments),
    encoding="utf-8"
)

# SRT subtitle format
def format_srt_time(seconds):
    milliseconds = round(seconds * 1000)

    hours = milliseconds // 3600000
    milliseconds %= 3600000

    minutes = milliseconds // 60000
    milliseconds %= 60000

    secs = milliseconds // 1000
    milliseconds %= 1000

    return (
        f"{hours:02}:{minutes:02}:{secs:02},"
        f"{milliseconds:03}"
    )


srt_content = ""

for index, segment in enumerate(all_segments, start=1):
    srt_content += (
        f"{index}\n"
        f"{format_srt_time(segment['start'])} --> "
        f"{format_srt_time(segment['end'])}\n"
        f"{segment['text']}\n\n"
    )

(BASE_DIR / "transcription_subtitles.srt").write_text(
    srt_content, encoding="utf-8"
)

# JSON format
(BASE_DIR / "transcription_timestamps.json").write_text(
    json.dumps(all_segments, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

print("\nExported files:")
print("- basic_transcription.txt")
print("- guided_transcription.txt")
print("- unguided_transcription.txt")
print("- chunked_transcription.txt")
print("- transcription_readable.txt")
print("- transcription_subtitles.srt")
print("- transcription_timestamps.json")

print("\n" + "=" * 50)
print("WHISPER TRANSCRIPTION COMPLETED")
print("=" * 50)
