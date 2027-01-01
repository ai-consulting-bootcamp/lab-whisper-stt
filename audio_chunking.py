
import argparse
import json
import math
from pathlib import Path

from pydub import AudioSegment


def parse_args():
    parser = argparse.ArgumentParser(
        description="Configurable audio chunking"
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=Path("audio/TX048clip.mp3")
    )

    parser.add_argument(
        "--chunk-seconds",
        type=int,
        default=30
    )

    parser.add_argument(
        "--chunk-dir",
        type=Path,
        default=Path("chunks")
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs")
    )

    parser.add_argument(
        "--overwrite",
        action="store_true"
    )

    return parser.parse_args()


def validate_chunk_duration(seconds):
    if type(seconds) is not int or seconds <= 0:
        raise ValueError(
            "Chunk duration must be a positive integer."
        )

    return seconds * 1000


def load_audio(audio_path):
    if not audio_path.is_file():
        raise ValueError("Audio file not found.")

    if audio_path.stat().st_size == 0:
        raise ValueError("Audio file is empty.")

    audio_format = audio_path.suffix.lower().lstrip(".")

    if audio_format not in ("mp3", "wav"):
        raise ValueError("Expected MP3 or WAV audio.")

    try:
        audio = AudioSegment.from_file(
            str(audio_path),
            format=audio_format
        )

    except Exception as error:
        raise ValueError(
            f"Audio loading failed: {type(error).__name__}"
        ) from error

    if len(audio) == 0:
        raise ValueError("Audio has no duration.")

    return audio


def validate_coverage(metadata, source_duration):
    if not metadata:
        raise ValueError("No chunk metadata available.")

    if not math.isfinite(source_duration) or source_duration <= 0:
        raise ValueError("Invalid source duration.")

    previous_end = 0.0

    for index, chunk in enumerate(metadata, start=1):
        if chunk["chunk_id"] != index:
            raise ValueError("Invalid chunk ordering.")

        start = chunk["start_seconds"]
        end = chunk["end_seconds"]
        duration = chunk["duration_seconds"]

        if not all(
            math.isfinite(value)
            for value in (start, end, duration)
        ):
            raise ValueError("Invalid timestamp values.")

        if not math.isclose(
            start,
            previous_end,
            rel_tol=0,
            abs_tol=0.001
        ):
            raise ValueError(
                "Gap or overlap detected between chunks."
            )

        if start < 0 or end <= start or duration <= 0:
            raise ValueError("Invalid chunk duration.")

        if not math.isclose(
            end - start,
            duration,
            rel_tol=0,
            abs_tol=0.001
        ):
            raise ValueError(
                "Chunk duration does not match timestamps."
            )

        previous_end = end

    if not math.isclose(
        previous_end,
        source_duration,
        rel_tol=0,
        abs_tol=0.001
    ):
        raise ValueError(
            "Chunks do not cover the full source duration."
        )

    return True


def split_audio(
    audio,
    chunk_seconds,
    chunk_dir,
    overwrite=False
):
    chunk_duration_ms = validate_chunk_duration(
        chunk_seconds
    )

    if len(audio) == 0:
        raise ValueError("Audio has no duration.")

    chunk_dir = Path(chunk_dir)
    chunk_dir.mkdir(parents=True, exist_ok=True)

    metadata = []

    for index, start_ms in enumerate(
        range(0, len(audio), chunk_duration_ms),
        start=1
    ):
        end_ms = min(
            start_ms + chunk_duration_ms,
            len(audio)
        )

        chunk_path = (
            chunk_dir / f"chunk_{index:03d}.wav"
        )

        metadata.append({
            "chunk_id": index,
            "file": str(chunk_path),
            "start_seconds": start_ms / 1000,
            "end_seconds": end_ms / 1000,
            "duration_seconds": (end_ms - start_ms) / 1000
        })

    validate_coverage(metadata, len(audio) / 1000)

    for record in metadata:
        chunk_path = Path(record["file"])

        if chunk_path.exists() and not overwrite:
            raise ValueError(
                f"Chunk already exists: {chunk_path}"
            )

        start_ms = round(record["start_seconds"] * 1000)
        end_ms = round(record["end_seconds"] * 1000)

        estimated_size = (
            (end_ms - start_ms)
            * audio.frame_rate
            * audio.frame_width / 1000
        )

        if estimated_size + 4096 >= 25_000_000:
            raise ValueError(
                "Chunk too large. Reduce --chunk-seconds."
            )

    for record in metadata:
        start_ms = round(record["start_seconds"] * 1000)
        end_ms = round(record["end_seconds"] * 1000)

        chunk = audio[start_ms:end_ms]
        chunk_path = Path(record["file"])

        with chunk.export(
            str(chunk_path),
            format="wav"
        ):
            pass

        if not 0 < chunk_path.stat().st_size < 25_000_000:
            raise ValueError("Invalid generated chunk size.")

        exported_audio = AudioSegment.from_wav(
            str(chunk_path)
        )

        if abs(len(exported_audio) - (end_ms - start_ms)) > 1:
            raise ValueError("Exported chunk duration mismatch.")

    return metadata


def main():
    args = parse_args()

    try:
        validate_chunk_duration(args.chunk_seconds)

        metadata_path = (
            args.output_dir / "chunk_metadata.json"
        )

        if metadata_path.exists() and not args.overwrite:
            raise ValueError(
                "Metadata already exists. "
                "Choose another output directory or use --overwrite."
            )

        audio = load_audio(args.input)

        metadata = split_audio(
            audio,
            args.chunk_seconds,
            args.chunk_dir,
            args.overwrite
        )

        args.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        metadata_path.write_text(
            json.dumps(metadata, indent=2),
            encoding="utf-8"
        )

        for record in metadata:
            print(
                f"Chunk {record['chunk_id']}: "
                f"{record['start_seconds']:.3f}s - "
                f"{record['end_seconds']:.3f}s"
            )

        print(f"Source duration: {len(audio) / 1000:.3f}s")
        print(f"Total chunks: {len(metadata)}")
        print("Full audio coverage validation passed.")
        print("Audio chunking successful!")
        print(f"Metadata saved: {metadata_path}")

    except (ValueError, OSError) as error:
        raise SystemExit(f"Error: {error}")


if __name__ == "__main__":
    main()
