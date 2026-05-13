from __future__ import annotations

import json
import re
from pathlib import Path

_EXPANSIONS_PATH = Path(__file__).parent.parent / 'expansions.json'

# Fixed radical abbreviations, applied in order (str.replace, no word boundaries)
_FIXED: list[tuple[str, str]] = [
    ('\u0109', 'comme'),   # ĉ  U+0109 LATIN SMALL LETTER C WITH CIRCUMFLEX
    ('\u0125', 'homme'),   # ĥ  U+0125 LATIN SMALL LETTER H WITH CIRCUMFLEX
    ('f\u0302', 'femme'),  # f\u0302  f + COMBINING CIRCUMFLEX ACCENT (no precomposed form)
    ('\ua757', 'que'),     # ꝗ  U+A757 LATIN SMALL LETTER Q WITH STROKE THROUGH DESCENDER
]

# \u00b0 (°) → ion only when preceded by a lowercase letter (incl. French accented)
_ION_RE = re.compile('(?<=[a-z\u00e7\u00e9\u00e0\u00ea\u00ee\u00f4\u00fb])\u00b0')


def _load_expansions(path: Path | None = None) -> dict[str, str]:
    p = path or _EXPANSIONS_PATH
    if p.exists():
        return json.loads(p.read_text(encoding='utf-8'))
    return {}


def expand(text: str, _expansions: dict[str, str] | None = None) -> str:
    """Expand personal handwriting abbreviations.

    Resolution order:
      1. expansions.json dictionary entries (longest key first)
      2. ĉ → comme
      3. ĥ → homme
      4. f̂ → femme
      5. ꝗ → que
      6. ° → ion (only after a lowercase letter)
      7. ə (U+0259) and β (U+03B2) are left intact
    """
    if _expansions is None:
        _expansions = _load_expansions()

    # 1. Dictionary entries, longest key first to avoid partial matches
    for key in sorted(_expansions, key=len, reverse=True):
        text = text.replace(key, _expansions[key])

    # 2–5. Fixed radical abbreviations
    for abbr, expansion in _FIXED:
        text = text.replace(abbr, expansion)

    # 6. Degree sign → ion after a lowercase letter
    text = _ION_RE.sub('ion', text)

    # ə (U+0259) and β (U+03B2): left intact intentionally
    return text
