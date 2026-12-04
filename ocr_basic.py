import argparse

import easyocr
import numpy as np
from PIL import Image

from image_preprocessing import PreprocessingOptions, preprocess_image


def read_text(image_path, preprocessing: PreprocessingOptions | None = None):
    reader = easyocr.Reader(["en"], gpu=False)
    if preprocessing is None or preprocessing == PreprocessingOptions():
        return reader.readtext(str(image_path))

    image = Image.open(str(image_path)).convert("RGB")
    processed = preprocess_image(image, preprocessing)
    return reader.readtext(np.array(processed))


def main():
    parser = argparse.ArgumentParser(description="Read text from an image.")
    parser.add_argument("image", help="Path to the image to scan")
    args = parser.parse_args()

    for _, text, confidence in read_text(args.image):
        print(f"{text} (confidence: {confidence:.2f})")


if __name__ == "__main__":
    main()