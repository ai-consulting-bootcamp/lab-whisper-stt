
import unittest

from compare_transcriptions import (
    word_error_rate,
    compare_transcriptions
)


class TestTranscriptionComparison(unittest.TestCase):

    def test_exact_match(self):
        self.assertEqual(
            word_error_rate("hip replacement", "hip replacement"),
            0.0
        )

    def test_substitution(self):
        self.assertEqual(
            word_error_rate("hip replacement", "knee replacement"),
            50.0
        )

    def test_deletion(self):
        self.assertEqual(
            word_error_rate("total hip replacement", "hip replacement"),
            33.33
        )

    def test_insertion(self):
        self.assertEqual(
            word_error_rate("hip replacement", "total hip replacement"),
            50.0
        )

    def test_normalization(self):
        self.assertEqual(
            word_error_rate("Hip replacement.", "hip replacement"),
            0.0
        )

    def test_empty_reference(self):
        with self.assertRaises(ValueError):
            word_error_rate("", "hip replacement")

    def test_empty_hypothesis(self):
        self.assertEqual(
            word_error_rate("hip replacement", ""),
            100.0
        )

    def test_comparison_report(self):
        report = compare_transcriptions(
            "The patient requires a total knee replacement.",
            "The patient requires a total hip replacement.",
            "The patient requires a total hip replacement."
        )

        self.assertEqual(
            report["unguided_wer_percent"],
            14.29
        )

        self.assertEqual(
            report["guided_wer_percent"],
            0.0
        )

        self.assertFalse(
            report["normalized_exact_match"]
        )

    def test_comparison_without_reference(self):
        report = compare_transcriptions(
            "hip replacement",
            "hip replacement"
        )

        self.assertTrue(report["normalized_exact_match"])
        self.assertNotIn("guided_wer_percent", report)

    def test_empty_transcription(self):
        with self.assertRaises(ValueError):
            compare_transcriptions("", "hip replacement")


if __name__ == "__main__":
    unittest.main()
