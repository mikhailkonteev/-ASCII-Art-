"""Цвет текста и фона в ANSI (последовательности SGR)."""

import re
from pathlib import Path

from ascii_art.models import Cell, plain_text


BASIC = [
    (0, 0, 0), (128, 0, 0), (0, 128, 0), (128, 128, 0),
    (0, 0, 128), (128, 0, 128), (0, 128, 128), (192, 192, 192),
    (128, 128, 128), (255, 0, 0), (0, 255, 0), (255, 255, 0),
    (0, 0, 255), (255, 0, 255), (0, 255, 255), (255, 255, 255),
]
LEVELS = [0, 95, 135, 175, 215, 255]
SGR = re.compile(r"\x1b\[([0-9;]*)m")


def palette_color(index):
    if index < 16:
        return BASIC[index]
    if index >= 232:
        gray = 8 + 10 * (index - 232)
        return gray, gray, gray
    # В палитре 6 * 6 * 6 комбинаций RGB, начиная с номера 16.
    n = index - 16
    return LEVELS[n // 36], LEVELS[n // 6 % 6], LEVELS[n % 6]


def palette_index(color):
    if color in BASIC:
        return BASIC.index(color)
    r, g, b = color
    if r == g == b and 8 <= r <= 238:
        return 232 + round((r - 8) / 10)

    return 16 + 36 * closest_level(r) + 6 * closest_level(g) + closest_level(b)


def closest_level(value):
    return min(range(6), key=lambda i: abs(LEVELS[i] - value))


def color_code(prefix, color, mode):
    if color is None:
        return ""
    if mode == "256":
        return f"\x1b[{prefix};5;{palette_index(color)}m"
    r, g, b = color
    return f"\x1b[{prefix};2;{r};{g};{b}m"


def encode(rows, mode="truecolor"):
    if mode == "mono":
        return plain_text(rows)
    lines = []
    for row in rows:
        parts = []
        previous = (None, None)
        for cell in row:
            colors = (cell.fg, cell.bg)
            if colors != previous:
                if previous != (None, None):
                    parts.append("\x1b[0m")
                parts.append(color_code(38, cell.fg, mode))
                parts.append(color_code(48, cell.bg, mode))
                previous = colors
            parts.append(cell.char)
        if previous != (None, None):
            parts.append("\x1b[0m")
        lines.append("".join(parts))
    return "\n".join(lines)


def change_colors(params, fg, bg):
    codes = [int(n or 0) for n in params.split(";")]
    i = 0
    while i < len(codes):
        code = codes[i]
        i += 1
        if code == 0:
            fg = bg = None
        elif code == 39:
            fg = None
        elif code == 49:
            bg = None
        elif 30 <= code <= 37:
            fg = BASIC[code - 30]
        elif 40 <= code <= 47:
            bg = BASIC[code - 40]
        elif 90 <= code <= 97:
            fg = BASIC[8 + code - 90]
        elif 100 <= code <= 107:
            bg = BASIC[8 + code - 100]
        elif code in (38, 48):
            # После 38 (текст) или 48 (фон) идёт 5;номер или 2;R;G;B.
            if i + 1 < len(codes) and codes[i] == 5:
                color = palette_color(min(255, codes[i + 1]))
                i += 2
            elif i + 3 < len(codes) and codes[i] == 2:
                r, g, b = codes[i + 1:i + 4]
                color = min(255, r), min(255, g), min(255, b)
                i += 4
            else:
                break
            if code == 38:
                fg = color
            else:
                bg = color
    return fg, bg


def parse(text):
    fg = bg = None
    rows = []
    for line in text.splitlines():
        row = []
        # После split чётные части содержат текст, нечётные — параметры SGR.
        for i, part in enumerate(SGR.split(line)):
            if i % 2:
                fg, bg = change_colors(part, fg, bg)
            else:
                row.extend(Cell(char, fg, bg) for char in part.expandtabs())
        rows.append(row)
    return rows or [[]]


def read_art(path):
    return parse(Path(path).read_text(encoding="utf-8-sig"))
