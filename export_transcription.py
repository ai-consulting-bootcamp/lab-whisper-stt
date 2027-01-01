
import argparse
import json
import math
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="Export validated timestamped transcriptions"
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=Path("outputs/timestamped_segments.json")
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


def format_timestamp(seconds, separator=","):
    if (
        type(seconds) not in (int, float)
        or not math.isfinite(seconds)
        or seconds < 0
    ):
        raise ValueError("Invalid timestamp.")

    if separator not in (",", "."):
        raise ValueError("Invalid timestamp separator.")

    milliseconds = round(seconds * 1000)

    hours, remainder = divmod(
        milliseconds, 3600000
    )

    minutes, remainder = divmod(
        remainder, 60000
    )

    secs, millis = divmod(
        remainder, 1000
    )

    return (
        f"{hours:02d}:{minutes:02d}:{secs:02d}"
        f"{separator}{millis:03d}"
    )


def validate_segments(segments):
    if not isinstance(segments, list) or not segments:
        raise ValueError("No valid segments found.")

    validated = []
    previous_end = 0.0

    for index, segment in enumerate(segments, start=1):

        if not isinstance(segment, dict):
            raise ValueError(
                f"Invalid segment record {index}."
            )

        start = segment.get("start_seconds")
        end = segment.get("end_seconds")
        text = segment.get("text")

        if (
            type(start) not in (int, float)
            or type(end) not in (int, float)
            or not math.isfinite(start)
            or not math.isfinite(end)
            or start < previous_end
            or end <= start
            or not isinstance(text, str)
            or not text.strip()
        ):
            raise ValueError(
                f"Invalid segment {index}."
            )

        if round(end * 1000) <= round(start * 1000):
            raise ValueError(
                f"Invalid rounded duration in segment {index}."
            )

        record = dict(segment)

        # Keep text consistent across TXT, SRT and JSON.
        record["text"] = " ".join(text.split())

        validated.append(record)
        previous_end = end

    return validated


def load_segments(input_path):
    try:
        segments = json.loads(
            Path(input_path).read_text(
                encoding="utf-8"
            )
        )

    except (OSError, ValueError) as error:
        raise ValueError(
            "Unable to read timestamped segments."
        ) from error

    return validate_segments(segments)


def build_export_content(segments):
    segments = validate_segments(segments)

    text_lines = []
    srt_blocks = []

    for index, segment in enumerate(segments, start=1):

        start = segment["start_seconds"]
        end = segment["end_seconds"]
        text = segment["text"]

        # Human-readable TXT format.
        text_lines.append(
            f"[{format_timestamp(start, '.')} - "
            f"{format_timestamp(end, '.')}] {text}"
        )

        # Standard SRT subtitle format.
        srt_blocks.append(
            f"{index}\n"
            f"{format_timestamp(start, ',')} --> "
            f"{format_timestamp(end, ',')}\n"
            f"{text}"
        )

    return {
        "txt": "\n".join(text_lines) + "\n",
        "srt": "\n\n".join(srt_blocks) + "\n\n",
        "json": json.dumps(
            segments,
            indent=2,
            ensure_ascii=False,
            allow_nan=False
        ) + "\n"
    }


def export_segments(
    segments,
    output_dir,
    overwrite=False
):
    output_dir = Path(output_dir)

    content = build_export_content(segments)

    paths = {
        extension: (
            output_dir
            / f"final_transcription.{extension}"
        )
        for extension in ("txt", "srt", "json")
    }

    # Check all output paths before writing any files.
    if not overwrite:
        for path in paths.values():
            if path.exists():
                raise ValueError(
                    f"Output already exists: {path}"
                )

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    for extension, path in paths.items():
        path.write_text(
            content[extension],
            encoding="utf-8"
        )

    return paths


def main():
    args = parse_args()

    try:
        segments = load_segments(args.input)

        paths = export_segments(
            segments,
            args.output_dir,
            overwrite=args.overwrite
        )

        print("Transcription export successful!")
        print(
            f"Total exported segments: {len(segments)}"
        )

        for extension, path in paths.items():
            print(f"{extension.upper()}: {path}")

    except (ValueError, OSError) as error:
        raise SystemExit(f"Error: {error}")


if __name__ == "__main__":
    main()
