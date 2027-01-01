
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from guided_transcription import (
    validate_prompt,
    transcribe_guided
)


class TestGuidedTranscription(unittest.TestCase):

    def test_valid_prompt(self):
        prompt = "Orthopaedics and surgical instrumentation"

        self.assertEqual(
            validate_prompt(prompt),
            prompt
        )

    def test_prompt_whitespace(self):
        self.assertEqual(
            validate_prompt("  Total hip replacement  "),
            "Total hip replacement"
        )

    def test_empty_prompt(self):
        with self.assertRaises(ValueError):
            validate_prompt("")

    def test_whitespace_only_prompt(self):
        with self.assertRaises(ValueError):
            validate_prompt("   ")

    def test_invalid_prompt_type(self):
        with self.assertRaises(ValueError):
            validate_prompt(123)

    def test_prompt_forwarded_to_api(self):
        client = Mock()

        client.audio.transcriptions.create.return_value = Mock(
            text="The surgical team is ready."
        )

        with TemporaryDirectory() as directory:
            audio_path = Path(directory) / "test.wav"
            audio_path.write_bytes(b"synthetic test data")

            response = transcribe_guided(
                client,
                audio_path,
                "Surgical terminology"
            )

        client.audio.transcriptions.create.assert_called_once()

        arguments = (
            client.audio.transcriptions.create.call_args.kwargs
        )

        self.assertEqual(
            arguments["prompt"],
            "Surgical terminology"
        )

        self.assertEqual(
            arguments["model"],
            "whisper-1"
        )

        self.assertEqual(
            arguments["response_format"],
            "json"
        )

        self.assertEqual(
            response.text,
            "The surgical team is ready."
        )


if __name__ == "__main__":
    unittest.main()
