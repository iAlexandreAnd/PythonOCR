import unittest

from PIL import Image

from image_preprocessing import (
    PreprocessingOptions,
    estimate_rotation_angle,
    preprocess_image,
)


class ImagePreprocessingTest(unittest.TestCase):
    def test_grayscale_returns_three_channel_rgb_image(self):
        image = Image.new("RGB", (20, 10), "red")

        processed = preprocess_image(
            image,
            PreprocessingOptions(grayscale=True),
        )

        self.assertEqual(processed.mode, "RGB")
        self.assertEqual(processed.getpixel((0, 0)), (76, 76, 76))

    def test_threshold_is_binary(self):
        image = Image.new("RGB", (2, 1))
        image.putpixel((0, 0), (100, 100, 100))
        image.putpixel((1, 0), (200, 200, 200))

        processed = preprocess_image(
            image,
            PreprocessingOptions(grayscale=True, threshold=160),
        )

        self.assertEqual(processed.getpixel((0, 0)), (0, 0, 0))
        self.assertEqual(processed.getpixel((1, 0)), (255, 255, 255))

    def test_preprocessing_does_not_mutate_original_image(self):
        image = Image.new("RGB", (20, 10), "white")

        processed = preprocess_image(
            image,
            PreprocessingOptions(grayscale=True, contrast=1.5),
        )

        self.assertIsNot(processed, image)
        self.assertEqual(image.mode, "RGB")

    def test_rotation_estimation_handles_plain_white_image(self):
        image = Image.new("RGB", (40, 20), "white")

        self.assertEqual(estimate_rotation_angle(image), 0.0)


if __name__ == "__main__":
    unittest.main()
