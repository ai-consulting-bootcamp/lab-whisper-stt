
import argparse
import json
import math
import os
import wave
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

from audio_chunking import validate_coverage


def parse_args():
    parser = argparse.ArgumentParser(
        description="Validated timestamped Whisper transcription"
    )

    parser.add_argument(
        "--metadata",
        type=Path,
        default=Path("outputs/chunk_metadata.json")
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs")
    )

    parser.add_argument(
        "--source-duration",
        type=float,
        required=True,
        help="Expected original audio duration in seconds"
    )

    parser.add_argument(
        "--overwrite",
        action="store_true"
    )

    return parser.parse_args()


def validate_metadata(chunks, source_duration):
    if not isinstance(chunks, list) or not chunks:
        raise ValueError("Invalid chunk metadata.")

    required_fields = {
        "chunk_id",
        "file",
        "start_seconds",
        "end_seconds",
        "duration_seconds"
    }

    seen_files = set()

    for chunk in chunks:
        if not isinstance(chunk, dict):
            raise ValueError("Invalid chunk record.")

        if not required_fields.issubset(chunk):
            raise ValueError("Missing chunk metadata fields.")

        if type(chunk["chunk_id"]) is not int:
            raise ValueError("Invalid chunk ID.")

        if (
            not isinstance(chunk["file"], str)
            or not chunk["file"].strip()
        ):
            raise ValueError("Invalid chunk file path.")

        path = Path(chunk["file"]).resolve()

        if path in seen_files:
            raise ValueError("Duplicate chunk file.")

        seen_files.add(path)

        for field in (
            "start_seconds",
            "end_seconds",
            "duration_seconds"
        ):
            value = chunk[field]

            if (
                type(value) not in (int, float)
                or not math.isfinite(value)
            ):
                raise ValueError(
                    f"Invalid metadata field: {field}"
                )

    validate_coverage(chunks, source_duration)

    return True


def validate_chunk_files(chunks):
    for chunk in chunks:
        path = Path(chunk["file"])

        if not path.is_file():
            raise ValueError(f"Missing file: {path}")

        if not 0 < path.stat().st_size < 25_000_000:
            raise ValueError(f"Invalid file size: {path}")

        try:
            with wave.open(str(path), "rb") as audio:
                actual_duration = (
                    audio.getnframes()
                    / audio.getframerate()
                )

        except (wave.Error, EOFError) as error:
            raise ValueError(
                f"Invalid WAV file: {path}"
            ) from error

        if not math.isclose(
            actual_duration,
            chunk["duration_seconds"],
            rel_tol=0,
            abs_tol=0.002
        ):
            raise ValueError(
                f"Audio duration mismatch: {path}"
            )

    return True


def load_metadata(metadata_path, source_duration):
    try:
        chunks = json.loads(
            Path(metadata_path).read_text(
                encoding="utf-8"
            )
        )

    except (OSError, ValueError) as error:
        raise ValueError(
            "Cannot read chunk metadata."
        ) from error

    validate_metadata(chunks, source_duration)
    validate_chunk_files(chunks)

    return chunks


def align_segments(segments, chunk):
    if not isinstance(segments, list):
        raise ValueError("Invalid segment response.")

    offset = chunk["start_seconds"]
    duration = chunk["duration_seconds"]

    aligned = []
    previous_end = 0.0

    for segment in segments:
        start = getattr(segment, "start", None)
        end = getattr(segment, "end", None)
        text = getattr(segment, "text", None)

        if (
            type(start) not in (int, float)
            or type(end) not in (int, float)
        ):
            raise ValueError("Invalid segment timestamps.")

        if (
            not math.isfinite(start)
            or not math.isfinite(end)
            or start < 0
            or end <= start
            or end > duration + 0.1
        ):
            raise ValueError("Invalid segment boundaries.")

        if not isinstance(text, str) or not text.strip():
            raise ValueError("Invalid segment text.")

        # Correct small model timestamp overruns.
        end = min(end, duration)

        if end <= start:
            raise ValueError("Invalid corrected duration.")

        if start < previous_end:
            raise ValueError("Overlapping speech segments.")

        global_start = round(offset + start, 3)
        global_end = round(offset + end, 3)

        if global_end <= global_start:
            raise ValueError("Invalid rounded timestamps.")

        aligned.append({
            "chunk_id": chunk["chunk_id"],
            "start_seconds": global_start,
            "end_seconds": global_end,
            "text": text.strip()
        })

        previous_end = end

    return aligned


def validate_global_segments(segments, source_duration):
    if not segments:
        raise ValueError("No speech segments available.")

    previous_end = 0.0

    for segment in segments:
        start = segment["start_seconds"]
        end = segment["end_seconds"]

        if (
            not math.isfinite(start)
            or not math.isfinite(end)
            or start < previous_end
            or end <= start
            or end > round(source_duration, 3)
        ):
            raise ValueError(
                "Invalid global segment ordering or coverage."
            )

        previous_end = end

    return True


def transcribe_chunks(client, chunks, source_duration):
    validate_metadata(chunks, source_duration)
    validate_chunk_files(chunks)

    all_segments = []
    raw_responses = []

    for chunk in chunks:
        chunk_id = chunk["chunk_id"]
        audio_path = Path(chunk["file"])

        print(f"Transcribing chunk {chunk_id}...")

        try:
            with audio_path.open("rb") as audio_file:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    response_format="verbose_json",
                    timestamp_granularities=["segment"]
                )

        except OpenAIError as error:
            raise ValueError(
                f"Chunk {chunk_id} failed: "
                f"{type(error).__name__}"
            ) from error

        segments = getattr(
            transcript,
            "segments",
            None
        )

        aligned = align_segments(segments, chunk)

        raw_responses.append({
            "chunk_id": chunk_id,
            "response": transcript.model_dump(mode="json")
        })

        all_segments.extend(aligned)

    validate_global_segments(
        all_segments,
        source_duration
    )

    return all_segments, raw_responses


def main():
    args = parse_args()

    try:
        if (
            not math.isfinite(args.source_duration)
            or args.source_duration <= 0
        ):
            raise ValueError("Invalid source duration.")

        segments_path = (
            args.output_dir
            / "timestamped_segments.json"
        )

        raw_path = (
            args.output_dir
            / "timestamped_raw_responses.json"
        )

        if not args.overwrite:
            for path in (segments_path, raw_path):
                if path.exists():
                    raise ValueError(
                        f"Output already exists: {path}"
                    )

        chunks = load_metadata(
            args.metadata,
            args.source_duration
        )

        print("Metadata and audio validation passed.")

        load_dotenv()

        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY is missing."
            )

        client = OpenAI(
            api_key=api_key,
            timeout=60.0,
            max_retries=2
        )

        all_segments, raw_responses = transcribe_chunks(
            client,
            chunks,
            args.source_duration
        )

        args.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        raw_path.write_text(
            json.dumps(
                raw_responses,
                indent=2,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        segments_path.write_text(
            json.dumps(
                all_segments,
                indent=2,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        print("Global timestamp validation passed.")
        print("Timestamped transcription successful!")
        print(f"Total segments: {len(all_segments)}")
        print(f"Segments saved: {segments_path}")
        print(f"Raw responses saved: {raw_path}")

    except (ValueError, OSError) as error:
        raise SystemExit(f"Error: {error}")


if __name__ == "__main__":
    main()
