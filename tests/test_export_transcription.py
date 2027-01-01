
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from export_transcription import (
    format_timestamp,
    validate_segments,
    load_segments,
    build_export_content,
    export_segments
)


FIXTURES = Path(__file__).parent / "fixtures"


class TestExportTranscription(unittest.TestCase):

    def setUp(self):
        self.segments = json.loads(
            (FIXTURES / "synthetic_segments.json")
            .read_text(encoding="utf-8")
        )

    def test_zero_timestamp(self):
        self.assertEqual(
            format_timestamp(0),
            "00:00:00,000"
        )

    def test_millisecond_formatting(self):
        self.assertEqual(
            format_timestamp(9.125),
            "00:00:09,125"
        )

    def test_minute_conversion(self):
        self.assertEqual(
            format_timestamp(65.25),
            "00:01:05,250"
        )

    def test_hour_conversion(self):
        self.assertEqual(
            format_timestamp(3661.125),
            "01:01:01,125"
        )

    def test_txt_separator(self):
        self.assertEqual(
            format_timestamp(2.5, "."),
            "00:00:02.500"
        )

    def test_invalid_separator(self):
        with self.assertRaises(ValueError):
            format_timestamp(2.5, ":")

    def test_negative_timestamp(self):
        with self.assertRaises(ValueError):
            format_timestamp(-1)

    def test_nonfinite_timestamp(self):
        for value in (float("nan"), float("inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    format_timestamp(value)

    def test_valid_segments(self):
        result = validate_segments(self.segments)

        self.assertEqual(len(result), 3)
        self.assertEqual(result, self.segments)

    def test_empty_segments(self):
        with self.assertRaises(ValueError):
            validate_segments([])

    def test_missing_segment_field(self):
        del self.segments[0]["text"]

        with self.assertRaises(ValueError):
            validate_segments(self.segments)

    def test_overlapping_segments(self):
        self.segments[1]["start_seconds"] = 2.0

        with self.assertRaises(ValueError):
            validate_segments(self.segments)

    def test_zero_duration(self):
        self.segments[0]["end_seconds"] = 0.0

        with self.assertRaises(ValueError):
            validate_segments(self.segments)

    def test_rounded_zero_duration(self):
        self.segments[0]["end_seconds"] = 0.0001

        with self.assertRaises(ValueError):
            validate_segments(self.segments)

    def test_empty_text(self):
        self.segments[0]["text"] = "   "

        with self.assertRaises(ValueError):
            validate_segments(self.segments)

    def test_whitespace_normalisation(self):
        self.segments[0]["text"] = (
            "  Surgical\n team   ready.  "
        )

        result = validate_segments(self.segments)

        self.assertEqual(
            result[0]["text"],
            "Surgical team ready."
        )

    def test_load_valid_fixture(self):
        result = load_segments(
            FIXTURES / "synthetic_segments.json"
        )

        self.assertEqual(result, self.segments)

    def test_malformed_json(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"

            path.write_text(
                "{invalid json",
                encoding="utf-8"
            )

            with self.assertRaises(ValueError):
                load_segments(path)

    def test_missing_input_file(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "missing.json"

            with self.assertRaises(ValueError):
                load_segments(path)

    def test_srt_structure(self):
        content = build_export_content(self.segments)

        blocks = content["srt"].strip().split("\n\n")

        self.assertEqual(len(blocks), 3)

        expected_times = [
            "00:00:00,000 --> 00:00:02,500",
            "00:00:03,000 --> 00:00:05,750",
            "00:00:06,000 --> 00:00:09,125"
        ]

        for index, block in enumerate(blocks):
            lines = block.splitlines()

            self.assertEqual(len(lines), 3)
            self.assertEqual(lines[0], str(index + 1))
            self.assertEqual(
                lines[1], expected_times[index]
            )
            self.assertEqual(
                lines[2], self.segments[index]["text"]
            )

    def test_txt_structure(self):
        content = build_export_content(self.segments)

        lines = content["txt"].splitlines()

        self.assertEqual(len(lines), 3)

        self.assertTrue(
            lines[0].startswith(
                "[00:00:00.000 - 00:00:02.500]"
            )
        )

        self.assertTrue(
            lines[2].startswith(
                "[00:00:06.000 - 00:00:09.125]"
            )
        )

    def test_json_structure(self):
        content = build_export_content(self.segments)

        result = json.loads(content["json"])

        self.assertEqual(result, self.segments)

    def test_cross_format_consistency(self):
        content = build_export_content(self.segments)

        txt_lines = content["txt"].splitlines()

        srt_blocks = (
            content["srt"].strip().split("\n\n")
        )

        json_segments = json.loads(content["json"])

        self.assertEqual(
            len(txt_lines),
            len(json_segments)
        )

        self.assertEqual(
            len(srt_blocks),
            len(json_segments)
        )

        for index, segment in enumerate(json_segments):
            expected_text = segment["text"]

            txt_text = txt_lines[index].split(
                "] ", 1
            )[1]

            srt_text = srt_blocks[index].splitlines()[2]

            self.assertEqual(txt_text, expected_text)
            self.assertEqual(srt_text, expected_text)

    def test_export_file_generation(self):
        with TemporaryDirectory() as directory:
            paths = export_segments(
                self.segments,
                directory
            )

            self.assertEqual(
                set(paths),
                {"txt", "srt", "json"}
            )

            for path in paths.values():
                self.assertTrue(path.is_file())
                self.assertGreater(path.stat().st_size, 0)

    def test_overwrite_protection(self):
        with TemporaryDirectory() as directory:
            paths = export_segments(
                self.segments,
                directory
            )

            original = paths["txt"].read_text(
                encoding="utf-8"
            )

            with self.assertRaises(ValueError):
                export_segments(
                    self.segments,
                    directory
                )

            self.assertEqual(
                paths["txt"].read_text(encoding="utf-8"),
                original
            )

    def test_explicit_overwrite(self):
        with TemporaryDirectory() as directory:
            export_segments(
                self.segments,
                directory
            )

            self.segments[0]["text"] = "Updated text."

            paths = export_segments(
                self.segments,
                directory,
                overwrite=True
            )

            result = json.loads(
                paths["json"].read_text(
                    encoding="utf-8"
                )
            )

            self.assertEqual(
                result[0]["text"],
                "Updated text."
            )

    def test_reproducible_export_evidence(self):
        with TemporaryDirectory() as directory:
            paths = export_segments(
                self.segments,
                directory
            )

            for extension, path in paths.items():
                expected = (
                    FIXTURES
                    / "exports"
                    / f"final_transcription.{extension}"
                )

                self.assertEqual(
                    path.read_text(encoding="utf-8"),
                    expected.read_text(encoding="utf-8")
                )


if __name__ == "__main__":
    unittest.main()
