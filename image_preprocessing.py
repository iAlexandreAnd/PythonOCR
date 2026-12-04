from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageEnhance, ImageOps


@dataclass(frozen=True)
class PreprocessingOptions:
    grayscale: bool = False
    contrast: float = 1.0
    threshold: int | None = None
    rotation_correction: bool = False


PREPROCESSING_PRESETS = {
    "original": PreprocessingOptions(),
    "grayscale": PreprocessingOptions(grayscale=True),
    "contrast": PreprocessingOptions(contrast=1.5),
    "threshold": PreprocessingOptions(grayscale=True, threshold=160),
    "grayscale_contrast": PreprocessingOptions(grayscale=True, contrast=1.5),
    "rotation_correction": PreprocessingOptions(rotation_correction=True),
}

#Rotation for now is extremely dependant on the grayscaling which makes it not reliable
#Grayscaling can have loss of details. Adding to the the Threshold value can make things worse
#I do not plan on using it much
def estimate_rotation_angle(image: Image.Image) -> float:
    try:
        import cv2
    except ImportError:
        return 0.0

    grayscale = np.array(image.convert("L"))
    edges = cv2.Canny(grayscale, 50, 150)
    lines = cv2.HoughLinesP(
        edges,
        1,
        np.pi / 180,
        threshold=50,
        minLineLength=max(20, min(image.size) // 8),
        maxLineGap=10,
    )
    if lines is None:
        return 0.0

    angles = []
    lengths = []
    for line in lines[:, 0]:
        x1, y1, x2, y2 = line
        length = float(np.hypot(x2 - x1, y2 - y1))
        angle = float(np.degrees(np.arctan2(y2 - y1, x2 - x1)))
        if abs(angle) <= 15:
            angles.append(angle)
            lengths.append(length)
        elif abs(abs(angle) - 180) <= 15:
            angles.append(angle - np.sign(angle) * 180)
            lengths.append(length)

    if not angles:
        return 0.0

    return float(np.average(angles, weights=lengths))


def preprocess_image(
    image: Image.Image,
    options: PreprocessingOptions | None = None,
) -> Image.Image:
    options = options or PreprocessingOptions()
    processed = image.convert("RGB")

    if options.grayscale:
        processed = processed.convert("L").convert("RGB")

    if options.contrast != 1.0:
        processed = ImageEnhance.Contrast(processed).enhance(options.contrast)

    if options.threshold is not None:
        processed = processed.convert("L").point(
            lambda pixel: 255 if pixel >= options.threshold else 0
        ).convert("RGB")

    if options.rotation_correction:
        angle = estimate_rotation_angle(processed)
        if abs(angle) >= 0.25:
            processed = processed.rotate(
                angle,
                resample=Image.Resampling.BICUBIC,
                expand=True,
                fillcolor="white",
            )

    return processed
