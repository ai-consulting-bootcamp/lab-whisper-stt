"""Helpers for chunked audio transcription and transcript export."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
import textwrap
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable


# Segment timestamps are required by this lab. The OpenAI API currently
# provides timestamp_granularities for whisper-1.
TRANSCRIPTION_MODEL = "whisper-1"
MAX_UPLOAD_BYTES = 25_000_000
SAFE_UPLOAD_BYTES = 24_000_000
DEFAULT_CHUNK_SECONDS = 10 * 60


@dataclass(frozen=True)
class TranscriptSegment:
    start: float
    end: float
    text: str


def _resolve_media_tool(name: str) -> str:
    """Find ffmpeg/ffprobe from PATH or a standard Gyan Winget install."""
    found = shutil.which(name)
    if found:
        return found

    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        packages = Path(local_app_data) / "Microsoft" / "WinGet" / "Packages"
        candidates = sorted(
            packages.glob(f"Gyan.FFmpeg.Essentials_*/ffmpeg-*-essentials_build/bin/{name}.exe")
        )
        if candidates:
            return str(candidates[-1])

    raise FileNotFoundError(
        f"Could not find {name}. Install FFmpeg and restart VS Code, or add its bin folder to PATH."
    )


def get_audio_info(audio_path: str | Path) -> dict[str, Any]:
    """Return duration, container size, codec, sample rate, and channel count."""
    path = Path(audio_path)
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")

    ffprobe = _resolve_media_tool("ffprobe")
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "format=duration,size:stream=codec_name,sample_rate,channels",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    metadata = json.loads(result.stdout)
    streams = metadata.get("streams", [])
    if not streams:
        raise ValueError(f"No audio stream found in {path}")

    stream = streams[0]
    audio_format = metadata.get("format", {})
    duration = float(audio_format.get("duration", stream.get("duration", 0)))
    return {
        "path": str(path),
        "duration_seconds": duration,
        "duration_minutes": duration / 60,
        "file_size_bytes": path.stat().st_size,
        "codec": stream.get("codec_name", "unknown"),
        "sample_rate": int(stream.get("sample_rate", 0)),
        "channels": int(stream.get("channels", 0)),
    }


def build_chunk_plan(duration_seconds: float, chunk_seconds: int = DEFAULT_CHUNK_SECONDS) -> list[tuple[float, float]]:
    """Return (start, duration) windows that cover an input without gaps."""
    if duration_seconds <= 0:
        raise ValueError("duration_seconds must be greater than zero")
    if chunk_seconds <= 0:
        raise ValueError("chunk_seconds must be greater than zero")

    plan: list[tuple[float, float]] = []
    start = 0.0
    while start < duration_seconds:
        length = min(float(chunk_seconds), duration_seconds - start)
        plan.append((start, length))
        start += length
    return plan


def _field(value: Any, name: str) -> Any:
    if isinstance(value, dict):
        return value[name]
    return getattr(value, name)


def _segments_from_response(response: Any, offset_seconds: float = 0.0) -> list[TranscriptSegment]:
    raw_segments = getattr(response, "segments", None)
    if raw_segments is None and hasattr(response, "model_dump"):
        raw_segments = response.model_dump().get("segments", [])
    if not raw_segments:
        return []

    segments = []
    for item in raw_segments:
        text = str(_field(item, "text")).strip()
        if not text:
            continue
        segments.append(
            TranscriptSegment(
                start=float(_field(item, "start")) + offset_seconds,
                end=float(_field(item, "end")) + offset_seconds,
                text=text,
            )
        )
    return segments


def transcribe_text(client: Any, audio_path: str | Path, prompt: str | None = None) -> str:
    """Transcribe one short file as plain text, optionally with context."""
    path = Path(audio_path)
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    if path.stat().st_size > MAX_UPLOAD_BYTES:
        raise ValueError(
            f"{path.name} is larger than the {MAX_UPLOAD_BYTES / (1024 * 1024):.0f} MiB upload limit; "
            "use transcribe_in_chunks() instead."
        )

    request: dict[str, Any] = {"model": TRANSCRIPTION_MODEL, "response_format": "text"}
    if prompt:
        request["prompt"] = prompt
    with path.open("rb") as audio_file:
        response = client.audio.transcriptions.create(file=audio_file, **request)
    return response if isinstance(response, str) else response.text


def transcribe_in_chunks(
    client: Any,
    audio_path: str | Path,
    prompt: str | None = None,
    chunk_seconds: int = DEFAULT_CHUNK_SECONDS,
    pause_seconds: float = 0.25,
) -> list[TranscriptSegment]:
    """Encode, transcribe, and timestamp sequential chunks without loading all audio into memory."""
    path = Path(audio_path)
    info = get_audio_info(path)
    duration = info["duration_seconds"]
    if chunk_seconds <= 0:
        raise ValueError("chunk_seconds must be greater than zero")

    ffmpeg = _resolve_media_tool("ffmpeg")
    segments: list[TranscriptSegment] = []
    start = 0.0
    chunk_number = 1

    with tempfile.TemporaryDirectory(prefix="lab5_stt_chunks_") as temporary_directory:
        temp_dir = Path(temporary_directory)
        while start < duration:
            chunk_length = min(float(chunk_seconds), duration - start)
            chunk_path = temp_dir / f"chunk_{chunk_number:04d}.mp3"

            # Re-encode speech as mono 16 kHz MP3. If the file still exceeds
            # the API limit, shorten this chunk and retry before uploading.
            while True:
                subprocess.run(
                    [
                        ffmpeg,
                        "-hide_banner",
                        "-loglevel",
                        "error",
                        "-y",
                        "-ss",
                        f"{start:.3f}",
                        "-i",
                        str(path),
                        "-t",
                        f"{chunk_length:.3f}",
                        "-vn",
                        "-ac",
                        "1",
                        "-ar",
                        "16000",
                        "-c:a",
                        "libmp3lame",
                        "-b:a",
                        "64k",
                        "-map_metadata",
                        "-1",
                        str(chunk_path),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                if chunk_path.stat().st_size <= SAFE_UPLOAD_BYTES:
                    break
                chunk_path.unlink(missing_ok=True)
                if chunk_length <= 1.0:
                    raise ValueError("Could not create a chunk below the API upload limit.")
                chunk_length = max(1.0, chunk_length / 2)

            request: dict[str, Any] = {
                "model": TRANSCRIPTION_MODEL,
                "response_format": "verbose_json",
                "timestamp_granularities": ["segment"],
            }
            if prompt:
                request["prompt"] = prompt
            with chunk_path.open("rb") as audio_file:
                response = client.audio.transcriptions.create(file=audio_file, **request)

            chunk_segments = _segments_from_response(response, offset_seconds=start)
            segments.extend(chunk_segments)
            print(
                f"Chunk {chunk_number}: {start:.1f}s-{min(start + chunk_length, duration):.1f}s, "
                f"{chunk_path.stat().st_size:,} bytes, {len(chunk_segments)} segments"
            )

            start = min(start + chunk_length, duration)
            chunk_number += 1
            if pause_seconds > 0 and start < duration:
                time.sleep(pause_seconds)

    return segments


def format_timestamp(seconds: float, decimal_separator: str = ",") -> str:
    """Format seconds as HH:MM:SS,mmm (SRT) or HH:MM:SS.mmm (plain text)."""
    total_ms = max(0, int(round(seconds * 1000)))
    hours, remainder = divmod(total_ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, milliseconds = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02}{decimal_separator}{milliseconds:03}"


def wrap_transcript_text(
    text: str,
    width: int = 88,
    initial_indent: str = "",
    subsequent_indent: str = "",
) -> str:
    """Wrap transcript prose to a readable width without splitting words."""
    normalized = " ".join(str(text).split())
    if not normalized:
        return ""
    return textwrap.fill(
        normalized,
        width=width,
        initial_indent=initial_indent,
        subsequent_indent=subsequent_indent,
        break_long_words=False,
        break_on_hyphens=False,
    )


def export_transcript(
    segments: Iterable[TranscriptSegment],
    output_directory: str | Path,
    stem: str = "transcript",
    source_file: str | None = None,
) -> dict[str, Path]:
    """Write timestamped TXT, SRT, and JSON outputs and return their paths."""
    output_dir = Path(output_directory)
    output_dir.mkdir(parents=True, exist_ok=True)
    segment_list = list(segments)
    if not segment_list:
        raise ValueError("No transcript segments to export")

    txt_path = output_dir / f"{stem}.txt"
    srt_path = output_dir / f"{stem}.srt"
    json_path = output_dir / f"{stem}.json"

    with txt_path.open("w", encoding="utf-8", newline="\n") as txt_file:
        for segment in segment_list:
            txt_file.write(
                f"[{format_timestamp(segment.start, '.')} - "
                f"{format_timestamp(segment.end, '.')}]\n"
            )
            txt_file.write(
                wrap_transcript_text(
                    segment.text,
                    width=88,
                    initial_indent="  ",
                    subsequent_indent="  ",
                )
                + "\n\n"
            )

    with srt_path.open("w", encoding="utf-8", newline="\n") as srt_file:
        for index, segment in enumerate(segment_list, start=1):
            srt_file.write(f"{index}\n")
            srt_file.write(
                f"{format_timestamp(segment.start)} --> {format_timestamp(segment.end)}\n"
            )
            srt_file.write(wrap_transcript_text(segment.text, width=42) + "\n\n")

    payload = {
        "source_file": source_file,
        "model": TRANSCRIPTION_MODEL,
        "segments": [asdict(segment) for segment in segment_list],
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"txt": txt_path, "srt": srt_path, "json": json_path}

