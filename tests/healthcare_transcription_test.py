import os
import json
import re
import wave
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

ROOT = Path(__file__).resolve().parents[1]
AUDIO_FILE = ROOT / "audio" / "healthcare_test.wav"
OUTPUT_FILE = ROOT / "outputs" / "healthcare_test_result.json"

REFERENCE_TEXT = (
    "The patient is scheduled for a total hip replacement. "
    "The surgical team has completed the preoperative safety checklist."
)


def normalize(text):
    return re.findall(r"\b\w+\b", text.lower())


def main():
    load_dotenv(ROOT / ".env")

    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("Error: OpenAI API key is missing.")

    if not AUDIO_FILE.is_file():
        raise SystemExit("Error: Test audio file not found.")

    if not 0 < AUDIO_FILE.stat().st_size <= 25_000_000:
        raise SystemExit("Error: Invalid audio file size.")

    try:
        with wave.open(str(AUDIO_FILE), "rb") as wav:
            if wav.getnframes() == 0:
                raise ValueError("Empty audio recording.")
    except (wave.Error, EOFError, ValueError) as error:
        raise SystemExit(f"Invalid WAV file: {error}")

    client = OpenAI(timeout=60.0, max_retries=2)

    try:
        with AUDIO_FILE.open("rb") as audio:
            response = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio,
                language="en"
            )
    except OpenAIError as error:
        raise SystemExit(
            f"Transcription failed: {type(error).__name__}"
        )

    transcript = response.text

    if not isinstance(transcript, str) or not transcript.strip():
        raise SystemExit("Error: Empty or invalid transcription.")

    exact_match = normalize(REFERENCE_TEXT) == normalize(transcript)

    result = {
        "model": "whisper-1",
        "audio_file": AUDIO_FILE.name,
        "reference_text": REFERENCE_TEXT,
        "transcription": transcript,
        "normalized_exact_match": exact_match
    }

    OUTPUT_FILE.parent.mkdir(exist_ok=True)

    OUTPUT_FILE.write_text(
        json.dumps(result, indent=4),
        encoding="utf-8"
    )

    print("Reference:", REFERENCE_TEXT)
    print("Transcription:", transcript)
    print("Exact match:", exact_match)
    print("Result saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()