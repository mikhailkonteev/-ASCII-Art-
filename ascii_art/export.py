"""Рисуем один и тот же холст для окна и для файла."""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from ascii_art.ansi import encode
from ascii_art.converter import save_ascii_art
from ascii_art.errors import AsciiArtError


WHITE = (240, 240, 240)
BLACK = (16, 16, 16)


@lru_cache(maxsize=32)
def load_font(size):
    for name in ("consola.ttf", "DejaVuSansMono.ttf", "Menlo.ttc"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


@lru_cache(maxsize=1024)
def symbol_mask(char, size):
    # Один раз рисуем букву белым. Затем её можно закрасить любым цветом.
    mask = Image.new("L", (size, 2 * size))
    font = load_font(round(size * 1.6))
    ImageDraw.Draw(mask).text((size / 2, size), char, 255, font=font, anchor="mm")
    return mask


def render(rows, size=10):
    width = max(1, max(len(row) for row in rows))
    image = Image.new("RGB", (width * size, len(rows) * 2 * size), BLACK)
    for y, row in enumerate(rows):
        for x, cell in enumerate(row):
            left = x * size
            top = y * 2 * size
            box = (left, top, left + size, top + 2 * size)
            if cell.bg is not None:
                image.paste(cell.bg, box)
            if cell.char != " ":
                image.paste(cell.fg or WHITE, box, symbol_mask(cell.char, size))
    return image


def save(rows, path):
    suffix = Path(path).suffix.lower()
    if suffix in (".bmp", ".png"):
        render(rows).save(path)
    elif suffix in (".ansi", ".ans", ".txt", ".asc"):
        mode = "mono" if suffix in (".txt", ".asc") else "truecolor"
        save_ascii_art(encode(rows, mode), path)
    else:
        raise AsciiArtError("Выберите формат .ansi, .txt, .png или .bmp")
