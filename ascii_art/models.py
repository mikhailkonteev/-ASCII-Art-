"""Ячейки символьного холста."""

from dataclasses import dataclass
from typing import Optional, Tuple


Color = Tuple[int, int, int]  # красный, зелёный, синий


@dataclass(frozen=True)
class Cell:
    char: str = " "
    fg: Optional[Color] = None
    bg: Optional[Color] = None


def blank(width, height):
    return [[Cell()] * width for _ in range(height)]


def plain_text(rows):
    lines = []
    for row in rows:
        lines.append("".join(cell.char for cell in row))
    return "\n".join(lines)
