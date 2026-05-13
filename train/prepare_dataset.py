from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image

from pipeline.preprocess import preprocess
from pipeline.segment import segment, save_line_images


def prepare_from_image(image_path: str, out_dir: str) -> list[str]:
    """
    Segment a page image into line images ready for manual annotation.

    For each line_NNNN.png produced, create a line_NNNN.gt.txt file
    containing the exact transcription of that line.
    """
    print(f"Processing {image_path}...")
    img = preprocess(image_path)
    lines = segment(img)
    paths = save_line_images(lines, out_dir)

    print(f"Extracted {len(paths)} lines to {out_dir}/")
    print("Next: fill in .gt.txt files, then run:")
    print(f"  python htr_md.py train --data {out_dir} --output models/my_model.mlmodel")
    return paths


def validate_dataset(data_dir: str) -> dict:
    """Check dataset completeness and report missing ground-truth files."""
    data = Path(data_dir)
    images = sorted(data.glob('*.png'))

    paired, missing_gt = [], []
    for img in images:
        gt = img.with_suffix('.gt.txt')
        if gt.exists() and gt.read_text(encoding='utf-8').strip():
            paired.append(img)
        else:
            missing_gt.append(img)

    report = {
        'total_images': len(images),
        'paired': len(paired),
        'missing_gt': [str(p) for p in missing_gt],
    }

    print(f"Dataset: {len(paired)}/{len(images)} pairs complete.")
    if missing_gt:
        print(f"Missing ground truth for {len(missing_gt)} images:", file=sys.stderr)
        for p in missing_gt[:10]:
            print(f"  {p.name}", file=sys.stderr)
        if len(missing_gt) > 10:
            print(f"  ... and {len(missing_gt) - 10} more", file=sys.stderr)

    return report


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Prepare training dataset from page images')
    parser.add_argument('--input', required=True, help='Page image to segment')
    parser.add_argument('--out-dir', required=True, help='Output directory for line images')
    args = parser.parse_args()

    prepare_from_image(args.input, args.out_dir)
