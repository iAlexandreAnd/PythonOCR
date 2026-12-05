import os
import unittest
from unittest.mock import patch

from evaluation.ocr_evaluation import (
    calculate_cer,
    calculate_wer,
    evaluate_ocr,
    evaluate_preprocessing,
    normalize_text,
)

IMAGE_PATH = os.environ.get("OCR_TEST_IMAGE")
EXPECTED_TEXT = os.environ.get("OCR_EXPECTED_TEXT")


@unittest.skipUnless(IMAGE_PATH, "Set OCR_TEST_IMAGE to run the image OCR test.")
class OCRImageTest(unittest.TestCase):
    def test_image_text_is_detected(self):
        from ocr_basic import read_text

        results = read_text(IMAGE_PATH)
        detected_text = " ".join(text for _, text, _ in results).casefold()
        self.assertTrue(detected_text.strip(), "No text was detected in the image.")

        if EXPECTED_TEXT:
            expected = " ".join(EXPECTED_TEXT.split()).casefold()
            normalized_detected = " ".join(detected_text.split())
            self.assertIn(
                expected,
                normalized_detected,
                "The expected phrase was not recognized.",
            )


class OCRMetricsTest(unittest.TestCase):
    def test_normalize_text_removes_case_and_whitespace_variation(self):
        self.assertEqual(normalize_text("  HELLO\n  world  "), "hello world")

    def test_cer_measures_imperfect_transcription(self):
        self.assertGreater(calculate_cer("hello", "hallo"), 0)
        self.assertEqual(calculate_cer("hello", "hello"), 0)

    def test_wer_measures_imperfect_transcription(self):
        self.assertEqual(calculate_wer("the quick fox", "the quick fox"), 0)
        self.assertGreater(calculate_wer("the quick fox", "the slow fox"), 0)

    def test_evaluation_report_contains_per_image_and_aggregate_scores(self):
        entries = [
            {"image": "clear.png", "ground_truth": "hello"},
            {"image": "difficult.png", "ground_truth": "world"},
        ]

        def recognize(image_path):
            return [(None, "hallo" if image_path == "clear.png" else "world", 1.0)]

        report = evaluate_ocr(entries, recognize)
        self.assertEqual(len(report["per_image"]), 2)
        self.assertGreater(report["per_image"][0]["cer"], 0)
        self.assertIn("cer", report["aggregate"])
        self.assertIn("wer", report["aggregate"])

    def test_preprocessing_comparison_reports_deltas_and_regressions(self):
        entries = [{"image": "clear.png", "ground_truth": "hello"}]

        def recognize(image_path, options):
            text = "hello" if options.grayscale else "hallo"
            return [(None, text, 1.0)]

        from dataclasses import dataclass

        @dataclass(frozen=True)
        class Options:
            grayscale: bool = False

        report = evaluate_preprocessing(
            entries,
            recognize,
            {
                "original": Options(),
                "grayscale": Options(grayscale=True),
            },
        )

        grayscale = next(
            item for item in report["comparison"] if item["preset"] == "grayscale"
        )
        self.assertEqual(grayscale["cer_delta_vs_original"], -0.2)
        self.assertFalse(grayscale["regression"])


class OCRLanguageTest(unittest.TestCase):
    @patch("easyocr.Reader")
    def test_read_text_uses_selected_languages(self, reader_factory):
        reader_factory.return_value.readtext.return_value = []

        from ocr_basic import read_text

        read_text("sample.png", languages=("fr", "en"))

        reader_factory.assert_called_once_with(["fr", "en"], gpu=False)

    @patch("easyocr.Reader")
    def test_read_text_defaults_to_english(self, reader_factory):
        reader_factory.return_value.readtext.return_value = []

        from ocr_basic import read_text

        read_text("sample.png")

        reader_factory.assert_called_once_with(["en"], gpu=False)

    def test_read_text_rejects_empty_language_selection(self):
        from ocr_basic import read_text

        with self.assertRaisesRegex(ValueError, "At least one OCR language"):
            read_text("sample.png", languages=())


if __name__ == "__main__":
    unittest.main()
