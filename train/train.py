from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def train(
    data_dir: str,
    output_model: str,
    base_model: str | None = None,
    epochs: int = 50,
) -> None:
    """Train a kraken HTR model on image/ground-truth pairs."""
    pairs = _find_pairs(Path(data_dir))

    if not pairs:
        raise FileNotFoundError(
            f"No valid image/ground-truth pairs found in {data_dir}. "
            "Each .png must have a matching non-empty .gt.txt file."
        )

    print(f"Training on {len(pairs)} line pairs (epochs={epochs})...")

    cmd = [
        'ketos', 'train',
        '--output', output_model,
        '--epochs', str(epochs),
    ]
    if base_model:
        cmd += ['--load', base_model]
    cmd += [str(p) for p in pairs]

    subprocess.run(cmd, check=True)
    print(f"Model saved to: {output_model}")


def _find_pairs(data: Path) -> list[Path]:
    pairs = []
    for img in sorted(data.glob('*.png')):
        gt = img.with_suffix('.gt.txt')
        if gt.exists() and gt.read_text(encoding='utf-8').strip():
            pairs.append(img)
        else:
            print(f"  Warning: {img.name} has no ground truth, skipping.", file=sys.stderr)
    return pairs
