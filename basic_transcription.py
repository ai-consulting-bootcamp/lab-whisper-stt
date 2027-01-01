
import argparse
import os
import re
import wave
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError


def parse_args():
    parser = argparse.ArgumentParser(
        description="Unguided Whisper audio transcription"
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=Path("audio/sample_short.wav"),
        help="Path to the input WAV file"
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="Directory for transcription results"
    )

    parser.add_argument(
        "--prefix",
        default="basic",
        help="Prefix for output filenames"
    )

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacement of existing output files"
    )

    return parser.parse_args()


def validate_audio(audio_path):
    if not audio_path.is_file():
        raise ValueError("Audio file not found.")

    if not 0 < audio_path.stat().st_size < 25_000_000:
        raise ValueError("Invalid audio file size.")

    if audio_path.suffix.lower() != ".wav":
        raise ValueError("Expected a WAV audio file.")

    try:
        with wave.open(str(audio_path), "rb") as audio:
            if audio.getnframes() == 0:
                raise ValueError("Empty audio recording.")

    except (wave.Error, EOFError) as error:
        raise ValueError("Invalid WAV audio content.") from error


def validate_response(response):
    text = getattr(response, "text", None)

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Empty or invalid transcription.")

    return text.strip()


def transcribe_audio(client, audio_path):
    with audio_path.open("rb") as audio_file:
        return client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="json"
        )


def main():
    args = parse_args()

    try:
        validate_audio(args.input)

        if not re.fullmatch(r"[A-Za-z0-9_-]+", args.prefix):
            raise ValueError("Invalid output prefix.")

        response_path = (
            args.output_dir / f"{args.prefix}_response.json"
        )

        text_path = (
            args.output_dir / f"{args.prefix}_transcription.txt"
        )

        if not args.overwrite:
            if response_path.exists() or text_path.exists():
                raise ValueError(
                    "Output already exists. "
                    "Choose another prefix or use --overwrite."
                )

        load_dotenv()

        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise ValueError("OPENAI_API_KEY is missing.")

        args.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        client = OpenAI(
            api_key=api_key,
            timeout=60.0,
            max_retries=2
        )

        response = transcribe_audio(
            client,
            args.input
        )

        text = validate_response(response)

        response_path.write_text(
            response.model_dump_json(indent=2),
            encoding="utf-8"
        )

        text_path.write_text(
            text,
            encoding="utf-8"
        )

        print("Transcription successful!")
        print(text)
        print(f"JSON saved: {response_path}")
        print(f"TXT saved: {text_path}")

    except (ValueError, OSError) as error:
        raise SystemExit(f"Error: {error}")

    except OpenAIError as error:
        raise SystemExit(
            f"Transcription failed: {type(error).__name__}"
        )


if __name__ == "__main__":
    main()
