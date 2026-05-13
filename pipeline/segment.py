from __future__ import annotations

from pathlib import Path
from PIL import Image


def segment(image: Image.Image) -> list[Image.Image]:
    """Segment a page image into individual line images using kraken blla."""
    try:
        from kraken import blla
    except ImportError:
        raise ImportError("kraken not found. Install with: pip install kraken")

    seg = blla.segment(image)
    line_images = []

    for line in seg.lines:
        bbox = _line_bbox(line)
        if bbox is None:
            continue
        cropped = image.crop(bbox)
        if cropped.size[0] > 0 and cropped.size[1] > 0:
            line_images.append(cropped)

    return line_images


def save_line_images(
    line_images: list[Image.Image],
    out_dir: str,
    prefix: str = '',
) -> list[str]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, img in enumerate(line_images):
        path = out / f"{prefix}line_{i:04d}.png"
        img.save(path)
        paths.append(str(path))
    return paths


def _line_bbox(line) -> tuple[int, int, int, int] | None:
    # Direct .bbox attribute (some kraken versions)
    for attr in ('bbox', 'bounding_box'):
        val = getattr(line, attr, None)
        if val is not None:
            return tuple(int(x) for x in val)

    # Derive from boundary polygon
    boundary = getattr(line, 'boundary', None)
    if boundary:
        xs = [p[0] for p in boundary]
        ys = [p[1] for p in boundary]
        return (int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys)))

    # Derive from baseline with vertical margin
    baseline = getattr(line, 'baseline', None)
    if baseline:
        xs = [p[0] for p in baseline]
        ys = [p[1] for p in baseline]
        margin = 20
        return (int(min(xs)), max(0, int(min(ys)) - margin),
                int(max(xs)), int(max(ys)) + margin)

    return None
