
import unittest
import wave
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock

from timestamped_transcription import (
    validate_metadata,
    validate_chunk_files,
    align_segments,
    validate_global_segments,
    transcribe_chunks
)


class TestTimestampedTranscription(unittest.TestCase):

    def setUp(self):
        self.metadata = [
            {
                "chunk_id": 1,
                "file": "chunk_001.wav",
                "start_seconds": 0.0,
                "end_seconds": 2.0,
                "duration_seconds": 2.0
            },
            {
                "chunk_id": 2,
                "file": "chunk_002.wav",
                "start_seconds": 2.0,
                "end_seconds": 4.0,
                "duration_seconds": 2.0
            }
        ]

    def test_valid_metadata(self):
        self.assertTrue(
            validate_metadata(self.metadata, 4.0)
        )

    def test_missing_metadata_field(self):
        del self.metadata[0]["end_seconds"]

        with self.assertRaises(ValueError):
            validate_metadata(self.metadata, 4.0)

    def test_duplicate_chunk_file(self):
        self.metadata[1]["file"] = (
            self.metadata[0]["file"]
        )

        with self.assertRaises(ValueError):
            validate_metadata(self.metadata, 4.0)

    def test_metadata_gap(self):
        self.metadata[1]["start_seconds"] = 2.5
        self.metadata[1]["duration_seconds"] = 1.5

        with self.assertRaises(ValueError):
            validate_metadata(self.metadata, 4.0)

    def test_metadata_overlap(self):
        self.metadata[1]["start_seconds"] = 1.5
        self.metadata[1]["duration_seconds"] = 2.5

        with self.assertRaises(ValueError):
            validate_metadata(self.metadata, 4.0)

    def test_incomplete_coverage(self):
        with self.assertRaises(ValueError):
            validate_metadata(self.metadata, 5.0)

    def test_invalid_chunk_order(self):
        with self.assertRaises(ValueError):
            validate_metadata(
                list(reversed(self.metadata)),
                4.0
            )

    def test_global_timestamp_alignment(self):
        segments = [
            SimpleNamespace(
                start=0.5,
                end=1.5,
                text="Surgical team ready."
            )
        ]

        result = align_segments(
            segments,
            self.metadata[1]
        )

        self.assertEqual(
            result[0]["start_seconds"], 2.5
        )

        self.assertEqual(
            result[0]["end_seconds"], 3.5
        )

    def test_negative_timestamp(self):
        segments = [
            SimpleNamespace(
                start=-0.5,
                end=1.0,
                text="Invalid timestamp."
            )
        ]

        with self.assertRaises(ValueError):
            align_segments(
                segments,
                self.metadata[0]
            )

    def test_zero_duration_segment(self):
        segments = [
            SimpleNamespace(
                start=1.0,
                end=1.0,
                text="Invalid duration."
            )
        ]

        with self.assertRaises(ValueError):
            align_segments(
                segments,
                self.metadata[0]
            )

    def test_empty_segment_text(self):
        segments = [
            SimpleNamespace(
                start=0.0,
                end=1.0,
                text=" "
            )
        ]

        with self.assertRaises(ValueError):
            align_segments(
                segments,
                self.metadata[0]
            )

    def test_small_timestamp_overrun(self):
        segments = [
            SimpleNamespace(
                start=1.0,
                end=2.05,
                text="Safety checklist completed."
            )
        ]

        result = align_segments(
            segments,
            self.metadata[0]
        )

        self.assertEqual(
            result[0]["end_seconds"], 2.0
        )

    def test_excessive_timestamp_overrun(self):
        segments = [
            SimpleNamespace(
                start=1.0,
                end=2.5,
                text="Invalid boundary."
            )
        ]

        with self.assertRaises(ValueError):
            align_segments(
                segments,
                self.metadata[0]
            )

    def test_natural_speech_pause(self):
        segments = [
            {
                "start_seconds": 0.0,
                "end_seconds": 1.0
            },
            {
                "start_seconds": 2.5,
                "end_seconds": 3.5
            }
        ]

        self.assertTrue(
            validate_global_segments(
                segments, 4.0
            )
        )

    def test_global_segment_overlap(self):
        segments = [
            {
                "start_seconds": 0.0,
                "end_seconds": 2.0
            },
            {
                "start_seconds": 1.5,
                "end_seconds": 3.0
            }
        ]

        with self.assertRaises(ValueError):
            validate_global_segments(
                segments, 4.0
            )

    def test_silent_chunk(self):
        self.assertEqual(
            align_segments([], self.metadata[0]),
            []
        )

    def test_missing_audio_file(self):
        with TemporaryDirectory() as directory:
            self.metadata[0]["file"] = str(
                Path(directory) / "missing.wav"
            )

            with self.assertRaises(ValueError):
                validate_chunk_files(self.metadata)

    def test_mock_api_multiple_chunks(self):
        with TemporaryDirectory() as directory:

            # Generate two synthetic WAV files.
            for chunk in self.metadata:
                path = (
                    Path(directory) / chunk["file"]
                )

                with wave.open(str(path), "wb") as audio:
                    audio.setnchannels(1)
                    audio.setsampwidth(2)
                    audio.setframerate(16000)
                    audio.writeframes(
                        b"\x00\x00" * 32000
                    )

                chunk["file"] = str(path)

            # Simulate two Whisper API responses.
            response_one = Mock()
            response_one.segments = [
                SimpleNamespace(
                    start=0.0,
                    end=1.5,
                    text="The surgical team is ready."
                )
            ]

            response_one.model_dump.return_value = {
                "text": "The surgical team is ready."
            }

            response_two = Mock()
            response_two.segments = [
                SimpleNamespace(
                    start=0.5,
                    end=1.5,
                    text="Safety checklist completed."
                )
            ]

            response_two.model_dump.return_value = {
                "text": "Safety checklist completed."
            }

            client = Mock()

            client.audio.transcriptions.create.side_effect = [
                response_one,
                response_two
            ]

            segments, raw_responses = transcribe_chunks(
                client,
                self.metadata,
                4.0
            )

            self.assertEqual(len(segments), 2)
            self.assertEqual(len(raw_responses), 2)

            self.assertEqual(
                segments[1]["start_seconds"], 2.5
            )

            self.assertEqual(
                segments[1]["end_seconds"], 3.5
            )

            self.assertEqual(
                client.audio.transcriptions.create.call_count,
                2
            )

            for call in (
                client.audio.transcriptions.create.call_args_list
            ):
                self.assertEqual(
                    call.kwargs["model"],
                    "whisper-1"
                )

                self.assertEqual(
                    call.kwargs["response_format"],
                    "verbose_json"
                )

                self.assertEqual(
                    call.kwargs["timestamp_granularities"],
                    ["segment"]
                )


if __name__ == "__main__":
    unittest.main()
