from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

_PDF_DPI = 300  # render resolution for PDF pages


def load_pages(path: str) -> list[Image.Image]:
    """Load and preprocess all pages from an image file or a multi-page PDF."""
    if Path(path).suffix.lower() == '.pdf':
        return _load_pdf_pages(path)
    return [preprocess(path)]


def _load_pdf_pages(path: str) -> list[Image.Image]:
    try:
        import fitz  # PyMuPDF
    except ImportError:
        raise ImportError(
            "PyMuPDF is required for PDF input. "
            "Install with: pip install PyMuPDF"
        )
    scale = _PDF_DPI / 72
    doc = fitz.open(path)
    pages = []
    for page in doc:
        pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csGRAY)
        img = Image.frombytes('L', (pix.width, pix.height), pix.samples)
        pages.append(_clean(img))
    doc.close()
    return pages


def preprocess(image_path: str) -> Image.Image:
    return _clean(Image.open(image_path).convert('L'))


def _clean(img: Image.Image) -> Image.Image:
    img = ImageOps.autocontrast(img, cutoff=2)
    img = _deskew(img)
    img = _binarize(img)
    return img


def _deskew(img: Image.Image) -> Image.Image:
    arr = np.array(img)
    angle = _find_skew_angle(arr)
    if abs(angle) > 0.1:
        img = img.rotate(angle, expand=True, fillcolor=255)
    return img


def _find_skew_angle(arr: np.ndarray) -> float:
    # Downsample for speed on large images
    h, w = arr.shape
    if max(h, w) > 1000:
        factor = max(h, w) // 1000
        small = Image.fromarray(arr).resize((w // factor, h // factor), Image.LANCZOS)
        arr = np.array(small)

    binary = (arr < 128).astype(np.uint8)
    best_score, best_angle = -1.0, 0.0

    for angle in np.arange(-10.0, 10.5, 0.5):
        rotated = _rotate_binary(binary, float(angle))
        score = float(rotated.sum(axis=1).var())
        if score > best_score:
            best_score = score
            best_angle = float(angle)

    return best_angle


def _rotate_binary(arr: np.ndarray, angle: float) -> np.ndarray:
    img = Image.fromarray((arr * 255).astype(np.uint8))
    rotated = img.rotate(angle, expand=False, fillcolor=0)
    return (np.array(rotated) // 255).astype(np.uint8)


def _binarize(img: Image.Image) -> Image.Image:
    arr = np.array(img)
    threshold = _otsu_threshold(arr)
    binary = (arr > threshold).astype(np.uint8) * 255
    return Image.fromarray(binary.astype(np.uint8))


def _otsu_threshold(arr: np.ndarray) -> int:
    hist, _ = np.histogram(arr.flatten(), bins=256, range=(0, 256))
    hist = hist.astype(float)
    total = hist.sum()
    total_sum = float(np.dot(np.arange(256), hist))

    best_t, best_var = 0, 0.0
    w_bg, sum_bg = 0.0, 0.0

    for t in range(256):
        w_bg += hist[t]
        if w_bg == 0:
            continue
        w_fg = total - w_bg
        if w_fg == 0:
            break
        sum_bg += t * hist[t]
        mean_bg = sum_bg / w_bg
        mean_fg = (total_sum - sum_bg) / w_fg
        var = w_bg * w_fg * (mean_bg - mean_fg) ** 2
        if var > best_var:
            best_var = var
            best_t = t

    return best_t
