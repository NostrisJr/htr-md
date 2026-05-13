from __future__ import annotations

import warnings
from PIL import Image


def transcribe(line_images: list[Image.Image], model_path: str) -> list[str]:
    """Run HTR on a list of line images and return raw transcription strings."""
    try:
        from kraken.lib import models
    except ImportError:
        raise ImportError("kraken not found. Install with: pip install kraken")

    network = models.load_any(model_path)
    results = []

    for i, img in enumerate(line_images):
        try:
            results.append(_predict_line(network, img))
        except Exception as exc:
            warnings.warn(f"Line {i} skipped ({exc})")
            results.append('')

    return results


def _predict_line(network, img: Image.Image) -> str:
    from kraken import rpred

    w, h = img.size
    bounds = {
        'text_direction': 'horizontal-lr',
        'lines': [{
            'baseline': [(0, h // 2), (w, h // 2)],
            'boundary': [(0, 0), (w, 0), (w, h), (0, h)],
        }],
    }

    for record in rpred.rpred(network, img, bounds):
        return record.prediction.strip()

    return ''
