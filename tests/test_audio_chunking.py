
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pydub import AudioSegment

from audio_chunking import (
    validate_chunk_duration,
    validate_coverage,
    split_audio
)


class TestAudioChunking(unittest.TestCase):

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

    def test_valid_chunk_duration(self):
        self.assertEqual(
            validate_chunk_duration(2),
            2000
        )

    def test_zero_chunk_duration(self):
        with self.assertRaises(ValueError):
            validate_chunk_duration(0)

    def test_negative_chunk_duration(self):
        with self.assertRaises(ValueError):
            validate_chunk_duration(-2)

    def test_invalid_chunk_duration_type(self):
        with self.assertRaises(ValueError):
            validate_chunk_duration("2")

    def test_complete_coverage(self):
        self.assertTrue(
            validate_coverage(self.metadata, 4.0)
        )

    def test_gap_detection(self):
        self.metadata[1]["start_seconds"] = 2.5
        self.metadata[1]["duration_seconds"] = 1.5

        with self.assertRaises(ValueError):
            validate_coverage(self.metadata, 4.0)

    def test_overlap_detection(self):
        self.metadata[1]["start_seconds"] = 1.5
        self.metadata[1]["duration_seconds"] = 2.5

        with self.assertRaises(ValueError):
            validate_coverage(self.metadata, 4.0)

    def test_incomplete_coverage(self):
        with self.assertRaises(ValueError):
            validate_coverage(self.metadata, 5.0)

    def test_invalid_chunk_order(self):
        self.metadata[1]["chunk_id"] = 3

        with self.assertRaises(ValueError):
            validate_coverage(self.metadata, 4.0)

    def test_duration_mismatch(self):
        self.metadata[1]["duration_seconds"] = 1.0

        with self.assertRaises(ValueError):
            validate_coverage(self.metadata, 4.0)

    def test_empty_metadata(self):
        with self.assertRaises(ValueError):
            validate_coverage([], 4.0)

    def test_partial_final_chunk(self):
        audio = AudioSegment.silent(duration=5500)

        with TemporaryDirectory() as directory:
            metadata = split_audio(
                audio,
                2,
                Path(directory)
            )

            self.assertEqual(len(metadata), 3)

            self.assertAlmostEqual(
                metadata[-1]["duration_seconds"],
                1.5
            )

            self.assertTrue(
                validate_coverage(metadata, 5.5)
            )

            for record in metadata:
                self.assertTrue(
                    Path(record["file"]).is_file()
                )


if __name__ == "__main__":
    unittest.main()
