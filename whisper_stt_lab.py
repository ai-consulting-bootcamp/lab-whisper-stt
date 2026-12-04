"""Whisper speech-to-text lab."""

import difflib
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from imageio_ffmpeg import get_ffmpeg_exe
from openai import OpenAI
from pydub import AudioSegment


PROJECT_DIR = Path(__file__).parent
AUDIO_FILE = PROJECT_DIR / "audio" / "arthur_the_rat.mp3"
OUTPUT_FILE = PROJECT_DIR / "outputs" / "basic_transcript.txt"
GUIDED_OUTPUT_FILE = PROJECT_DIR / "outputs" / "guided_transcript.txt"
COMPARISON_OUTPUT_FILE = PROJECT_DIR / "outputs" / "transcription_comparison.txt"
CHUNK_DURATION_SECONDS = 60
CHUNKED_OUTPUT_FILE = PROJECT_DIR / "outputs" / "chunked_transcript.json"
FINAL_TEXT_OUTPUT = PROJECT_DIR / "outputs" / "final_transcript.txt"
FINAL_SRT_OUTPUT = PROJECT_DIR / "outputs" / "final_transcript.srt"
FINAL_JSON_OUTPUT = PROJECT_DIR / "outputs" / "final_transcript.json"

# Vocabulary and names from the sample audio. This gives Whisper useful spelling
# context; it is not an instruction to summarize or rewrite the recording.
GUIDANCE_PROMPT = (
    "Arthur the Rat, Aunt Josephine, coldblooded, greasy blade of grass, "
    "joists, rafters, cupola, horse barn, cooped up, shirker, undaunted."
)


# ================================================================
# STEP 1: SETTING UP THE ENVIRONMENT
# ================================================================
def step_1_setup() -> None:
    """Load configuration, configure local FFmpeg, and create folders."""
    load_dotenv(PROJECT_DIR / ".env")

    AudioSegment.converter = get_ffmpeg_exe()

    for directory_name in ("audio", "chunks", "outputs"):
        (PROJECT_DIR / directory_name).mkdir(exist_ok=True)

    api_key = os.getenv("CODEX_API_KEY")
    if not api_key:
        raise RuntimeError(
            "CODEX_API_KEY is missing. Add your key to .env, then run this step again."
        )

    # This only constructs the client; it does not call the API.
    client = OpenAI(api_key=api_key)

    print("Step 1 setup complete.")
    print(f"OpenAI client initialized: {type(client).__name__}")
    print(f"Project-local FFmpeg: {AudioSegment.converter}")
    print("Created directories: audio/, chunks/, outputs/")


# ================================================================
# STEP 2: DOWNLOADING AND CHECKING SAMPLE AUDIO
# ================================================================
def step_2_check_audio() -> None:
    """Verify the sample audio exists and print its properties."""
    if not AUDIO_FILE.exists():
        raise FileNotFoundError(f"Audio file not found: {AUDIO_FILE}")

    AudioSegment.converter = get_ffmpeg_exe()
    audio = AudioSegment.from_file(AUDIO_FILE)

    print("Step 2 audio check complete.")
    print(f"File: {AUDIO_FILE.name}")
    print(f"Size: {AUDIO_FILE.stat().st_size / (1024 * 1024):.2f} MB")
    print(f"Format: {AUDIO_FILE.suffix.lstrip('.').upper()}")
    print(f"Duration: {len(audio) / 1000:.2f} seconds")
    print(f"Channels: {audio.channels}")
    print(f"Sample rate: {audio.frame_rate} Hz")
    print(f"Sample width: {audio.sample_width} bytes")


# ================================================================
# STEP 3: BASIC TRANSCRIPTION WITHOUT CHUNKING OR A PROMPT
# ================================================================
def step_3_transcribe() -> None:
    """Send the complete sample file in one request and save its transcript."""
    load_dotenv(PROJECT_DIR / ".env")

    api_key = os.getenv("CODEX_API_KEY")
    if not api_key:
        raise RuntimeError(
            "CODEX_API_KEY is missing. Add your key to .env, then run this step again."
        )
    if not AUDIO_FILE.exists():
        raise FileNotFoundError(f"Audio file not found: {AUDIO_FILE}")

    client = OpenAI(api_key=api_key)

    print(f"Transcribing {AUDIO_FILE.name}...")
    with AUDIO_FILE.open("rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
        )

    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    OUTPUT_FILE.write_text(transcription.text.strip() + "\n", encoding="utf-8")

    print("Transcription complete.\n")
    print(transcription.text)
    print(f"\nSaved to: {OUTPUT_FILE}")


# ================================================================
# STEP 4: GUIDED TRANSCRIPTION WITH A PROMPT
# ================================================================
def step_4_guided_transcribe() -> None:
    """Transcribe the same audio with vocabulary and name guidance."""
    load_dotenv(PROJECT_DIR / ".env")

    api_key = os.getenv("CODEX_API_KEY")
    if not api_key:
        raise RuntimeError(
            "CODEX_API_KEY is missing. Add your key to .env, then run this step again."
        )
    if not AUDIO_FILE.exists():
        raise FileNotFoundError(f"Audio file not found: {AUDIO_FILE}")

    client = OpenAI(api_key=api_key)

    print(f"Transcribing {AUDIO_FILE.name} with guidance...")
    print(f"Prompt vocabulary: {GUIDANCE_PROMPT}")
    with AUDIO_FILE.open("rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            prompt=GUIDANCE_PROMPT,
        )

    GUIDED_OUTPUT_FILE.parent.mkdir(exist_ok=True)
    GUIDED_OUTPUT_FILE.write_text(
        transcription.text.strip() + "\n", encoding="utf-8"
    )

    print("Guided transcription complete.\n")
    print(transcription.text)
    print(f"\nSaved to: {GUIDED_OUTPUT_FILE}")


# ================================================================
# STEP 5: COMPARE UNGUIDED AND GUIDED TRANSCRIPTIONS
# ================================================================
def step_5_compare_transcriptions() -> None:
    """Compare the existing no-prompt and prompted transcript files."""
    if not OUTPUT_FILE.exists():
        raise FileNotFoundError(
            f"Unguided transcript not found: {OUTPUT_FILE}. Complete Step 3 first."
        )
    if not GUIDED_OUTPUT_FILE.exists():
        raise FileNotFoundError(
            f"Guided transcript not found: {GUIDED_OUTPUT_FILE}. Complete Step 4 first."
        )

    unguided = OUTPUT_FILE.read_text(encoding="utf-8").strip()
    guided = GUIDED_OUTPUT_FILE.read_text(encoding="utf-8").strip()
    difference = "".join(
        difflib.unified_diff(
            unguided.splitlines(keepends=True),
            guided.splitlines(keepends=True),
            fromfile="unguided transcript",
            tofile="guided transcript",
        )
    )

    comparison = (
        "UNGUIDED TRANSCRIPT\n"
        "===================\n"
        f"{unguided}\n\n"
        "GUIDED TRANSCRIPT\n"
        "=================\n"
        f"{guided}\n\n"
        "UNIFIED DIFF\n"
        "============\n"
        f"{difference or 'No differences found.'}"
    )

    COMPARISON_OUTPUT_FILE.write_text(comparison, encoding="utf-8")
    print(comparison)
    print(f"\nSaved to: {COMPARISON_OUTPUT_FILE}")


# ================================================================
# STEP 6: SPLIT AUDIO INTO CHUNKS
# ================================================================
def step_6_chunk_audio() -> None:
    """Split the source audio into manageable MP3 files."""
    if not AUDIO_FILE.exists():
        raise FileNotFoundError(f"Audio file not found: {AUDIO_FILE}")

    AudioSegment.converter = get_ffmpeg_exe()
    audio = AudioSegment.from_file(AUDIO_FILE)
    chunk_duration_ms = CHUNK_DURATION_SECONDS * 1000
    chunks_directory = PROJECT_DIR / "chunks"
    chunks_directory.mkdir(exist_ok=True)

    total_chunks = (len(audio) + chunk_duration_ms - 1) // chunk_duration_ms
    print(
        f"Splitting {AUDIO_FILE.name} into {CHUNK_DURATION_SECONDS}-second chunks..."
    )

    for chunk_number in range(total_chunks):
        start_ms = chunk_number * chunk_duration_ms
        end_ms = min(start_ms + chunk_duration_ms, len(audio))
        chunk = audio[start_ms:end_ms]
        chunk_path = chunks_directory / f"chunk_{chunk_number:03d}.mp3"
        chunk.export(chunk_path, format="mp3")
        print(
            f"Created {chunk_path.name}: "
            f"{start_ms / 1000:.2f}s–{end_ms / 1000:.2f}s "
            f"({chunk_path.stat().st_size / (1024 * 1024):.2f} MB)"
        )

    print(f"Created {total_chunks} chunks in {chunks_directory}/")


# ================================================================
# STEP 7: TRANSCRIBE CHUNKS AND ADD TIMESTAMPS
# ================================================================
def _response_value(item, key):
    """Read a value from either an SDK object or a dictionary."""
    if isinstance(item, dict):
        return item.get(key)
    return getattr(item, key, None)


def step_7_transcribe_chunks() -> None:
    """Transcribe every chunk and convert local times to full-audio times."""
    load_dotenv(PROJECT_DIR / ".env")

    api_key = os.getenv("CODEX_API_KEY")
    if not api_key:
        raise RuntimeError(
            "CODEX_API_KEY is missing. Add your key to .env, then run this step again."
        )

    chunks_directory = PROJECT_DIR / "chunks"
    chunk_files = sorted(chunks_directory.glob("chunk_*.mp3"))
    if not chunk_files:
        raise FileNotFoundError(
            "No audio chunks found. Complete Step 6 before Step 7."
        )

    client = OpenAI(api_key=api_key)
    all_segments = []

    for chunk_number, chunk_path in enumerate(chunk_files):
        chunk_offset = chunk_number * CHUNK_DURATION_SECONDS
        print(f"Transcribing {chunk_path.name} (offset: {chunk_offset}s)...")

        with chunk_path.open("rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="verbose_json",
                timestamp_granularities=["segment"],
            )

        segments = _response_value(transcription, "segments") or []
        for segment in segments:
            start = float(_response_value(segment, "start") or 0) + chunk_offset
            end = float(_response_value(segment, "end") or 0) + chunk_offset
            text = (_response_value(segment, "text") or "").strip()
            all_segments.append(
                {
                    "start": round(start, 2),
                    "end": round(end, 2),
                    "text": text,
                    "source_chunk": chunk_path.name,
                }
            )

    result = {
        "audio_file": AUDIO_FILE.name,
        "chunk_duration_seconds": CHUNK_DURATION_SECONDS,
        "segments": all_segments,
    }
    CHUNKED_OUTPUT_FILE.parent.mkdir(exist_ok=True)
    CHUNKED_OUTPUT_FILE.write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print(f"Created {len(all_segments)} timestamped segments.")
    print(f"Saved to: {CHUNKED_OUTPUT_FILE}")


# ================================================================
# STEP 8: EXPORT TRANSCRIPT IN MULTIPLE FORMATS
# ================================================================
def _format_text_timestamp(seconds: float) -> str:
    """Format seconds as a readable HH:MM:SS timestamp."""
    total_seconds = int(seconds)
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds_remainder = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds_remainder:02d}"


def _format_srt_timestamp(seconds: float) -> str:
    """Format seconds as an SRT timestamp with milliseconds."""
    total_milliseconds = int(round(seconds * 1000))
    hours, remainder = divmod(total_milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    seconds_remainder, milliseconds = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds_remainder:02d},{milliseconds:03d}"


def step_8_export_transcript() -> None:
    """Export the timestamped transcript as TXT, SRT, and JSON."""
    if not CHUNKED_OUTPUT_FILE.exists():
        raise FileNotFoundError(
            f"Chunked transcript not found: {CHUNKED_OUTPUT_FILE}. "
            "Complete Step 7 first."
        )

    data = json.loads(CHUNKED_OUTPUT_FILE.read_text(encoding="utf-8"))
    segments = data.get("segments", [])

    readable_lines = []
    srt_blocks = []
    for number, segment in enumerate(segments, start=1):
        start = float(segment["start"])
        end = float(segment["end"])
        text = segment["text"]
        readable_lines.append(
            f"[{_format_text_timestamp(start)} - {_format_text_timestamp(end)}] {text}"
        )
        srt_blocks.append(
            f"{number}\n"
            f"{_format_srt_timestamp(start)} --> {_format_srt_timestamp(end)}\n"
            f"{text}\n"
        )

    FINAL_TEXT_OUTPUT.write_text("\n".join(readable_lines) + "\n", encoding="utf-8")
    FINAL_SRT_OUTPUT.write_text("\n".join(srt_blocks), encoding="utf-8")
    FINAL_JSON_OUTPUT.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print("Export complete:")
    print(f"  - {FINAL_TEXT_OUTPUT}")
    print(f"  - {FINAL_SRT_OUTPUT}")
    print(f"  - {FINAL_JSON_OUTPUT}")


def main() -> None:
    """Run the complete lab workflow in order."""
    print("Starting Whisper speech-to-text lab...\n")
    step_1_setup()
    print()
    step_2_check_audio()
    print()
    step_3_transcribe()
    print()
    step_4_guided_transcribe()
    print()
    step_5_compare_transcriptions()
    print()
    step_6_chunk_audio()
    print()
    step_7_transcribe_chunks()
    print()
    step_8_export_transcript()
    print("\nWhisper lab complete.")


if __name__ == "__main__":
    main()
