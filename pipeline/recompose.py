from __future__ import annotations

import re
from typing import List

_MARKDOWN_BLOCK = re.compile(r'^(#{1,6} |[-*] |\*\*)')


def recompose(lines: List[str]) -> str:
    """Recompose OCR line list into extended Markdown text."""
    blocks: list[str] = []
    text_buf: list[str] = []
    poetry_buf: list[str] = []
    in_poetry = False

    def flush_text() -> None:
        if text_buf:
            blocks.append(' '.join(text_buf))
            text_buf.clear()

    def flush_poetry() -> None:
        nonlocal in_poetry
        if poetry_buf:
            blocks.append('\n'.join(poetry_buf))
            poetry_buf.clear()
        in_poetry = False

    for raw in lines:
        line = raw.strip()

        if not line:
            if not in_poetry:
                flush_text()
            continue

        if in_poetry:
            poetry_buf.append(line)
            if line == '§§' or (len(line) > 2 and line.endswith('§§')):
                flush_poetry()
            continue

        if line.startswith('§§'):
            flush_text()
            rest = line[2:].strip()
            if rest.endswith('§§'):
                # Single-line poetry block: §§ content §§
                blocks.append(line)
            else:
                in_poetry = True
                poetry_buf.append(line)
            continue

        if _MARKDOWN_BLOCK.match(line):
            flush_text()
            blocks.append(line)
            continue

        text_buf.append(line)

    if in_poetry:
        flush_poetry()
    else:
        flush_text()

    return '\n\n'.join(blocks)
