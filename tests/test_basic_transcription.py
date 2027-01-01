
import unittest
from types import SimpleNamespace

from basic_transcription import validate_response


class TestResponseValidation(unittest.TestCase):

    def test_valid_response(self):
        response = SimpleNamespace(
            text="The surgical team is ready."
        )

        self.assertEqual(
            validate_response(response),
            "The surgical team is ready."
        )

    def test_whitespace_normalization(self):
        response = SimpleNamespace(
            text="  The patient is ready.  "
        )

        self.assertEqual(
            validate_response(response),
            "The patient is ready."
        )

    def test_empty_response(self):
        response = SimpleNamespace(text="")

        with self.assertRaises(ValueError):
            validate_response(response)

    def test_whitespace_only_response(self):
        response = SimpleNamespace(text="   ")

        with self.assertRaises(ValueError):
            validate_response(response)

    def test_missing_text_field(self):
        response = SimpleNamespace()

        with self.assertRaises(ValueError):
            validate_response(response)

    def test_invalid_text_type(self):
        response = SimpleNamespace(text=123)

        with self.assertRaises(ValueError):
            validate_response(response)

    def test_none_response(self):
        with self.assertRaises(ValueError):
            validate_response(None)


if __name__ == "__main__":
    unittest.main()
