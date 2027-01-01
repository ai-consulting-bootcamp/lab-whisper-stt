
import argparse
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

from basic_transcription import (
    validate_audio,
    validate_response
)


DEFAULT_PROMPT = (
    "International trade, Mexican customs, "
    "pedimentos, export shipping, commercial "
    "invoices, appraisal sheets and freight."
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Guided Whisper audio transcription"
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
        default="guided",
        help="Prefix for output filenames"
    )

    parser.add_argument(
        "--prompt",
        default=DEFAULT_PROMPT,
        help="Contextual vocabulary for transcription"
    )

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacement of existing output files"
    )

    return parser.parse_args()


def validate_prompt(prompt):
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt must not be empty.")

    return prompt.strip()


def transcribe_guided(client, audio_path, prompt):
    prompt = validate_prompt(prompt)

    with audio_path.open("rb") as audio_file:
        return client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="json",
            prompt=prompt
        )


def main():
    args = parse_args()

    try:
        validate_audio(args.input)
        prompt = validate_prompt(args.prompt)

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

        response = transcribe_guided(
            client,
            args.input,
            prompt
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

        print("Guided transcription successful!")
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
