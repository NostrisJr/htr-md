from __future__ import annotations

import re

_NBSP = '\u00a0'   # non-breaking space
_RSQUO = '\u2019'  # right single quotation mark (curly apostrophe)
_LAQUO = '\u00ab'  # left guillemet
_RAQUO = '\u00bb'  # right guillemet


def clean(text: str) -> str:
    # Straight double quotes -> guillemets
    text = re.sub(r'"([^"]*)"', _LAQUO + r'\1' + _RAQUO, text)
    # Straight apostrophe -> curly apostrophe
    text = text.replace("'", _RSQUO)
    # Regular space before : ; ! ? -> non-breaking space
    text = re.sub(r' ([;:!?])', _NBSP + r'\1', text)
    return text
