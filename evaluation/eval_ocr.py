import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from evaluation.ocr_evaluation import evaluate_preprocessing, load_evaluation_set
from image_preprocessing import PREPROCESSING_PRESETS


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate EasyOCR against a labeled image set."
    )
    parser.add_argument(
        "evaluation_set",
        nargs="?",
        default="evaluation/evaluation_set.json",
        help="JSON or CSV evaluation set",
    )
    parser.add_argument(
        "--preprocess",
        nargs="+",
        choices=list(PREPROCESSING_PRESETS),
        default=["original"],
        help="Preprocessing presets to compare",
    )
    args = parser.parse_args()

    entries = load_evaluation_set(args.evaluation_set)
    if entries:
        from ocr_basic import read_text
        recognize = lambda image_path, options: read_text(image_path, options)
    else:
        recognize = lambda _image_path, _options: []

    preset_names = ["original"] + [
        name for name in args.preprocess if name != "original"
    ]
    presets = {name: PREPROCESSING_PRESETS[name] for name in preset_names}
    report = evaluate_preprocessing(entries, recognize, presets)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
