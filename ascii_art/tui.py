"""Просмотр в терминале. Координаты прокрутки считаются после зума."""

import curses
from math import ceil
from pathlib import Path

from ascii_art.ansi import BASIC, palette_index, read_art


ZOOM = [0.5, 1, 2, 3, 4]


def color_number(rgb, default):
    if rgb is None:
        return default
    if curses.COLORS >= 256:
        return palette_index(rgb)
    r, g, b = rgb

    def distance(i):
        red, green, blue = BASIC[i]
        return (r - red) ** 2 + (g - green) ** 2 + (b - blue) ** 2

    return min(range(8), key=distance)


def style(cell, pairs):
    if cell.fg is None and cell.bg is None:
        return 0
    if not curses.has_colors():
        return 0
    fg = color_number(cell.fg, curses.COLOR_WHITE)
    bg = color_number(cell.bg, curses.COLOR_BLACK)
    key = (fg, bg)
    if key not in pairs:
        number = len(pairs) + 1
        if number >= min(curses.COLOR_PAIRS, 256):
            return 0
        curses.init_pair(number, fg, bg)
        pairs[key] = curses.color_pair(number)
    return pairs[key]


def ask_path(screen):
    screen.erase()
    screen.addstr(0, 0, "File: ")
    curses.echo()
    try:
        return screen.getstr().decode("utf-8").strip().strip('"')
    finally:
        curses.noecho()


def draw_rows(screen, rows, x, y, scale, pairs):
    """Рисует видимую часть холста, оставляя нижнюю строку для подсказок."""
    height, width = screen.getmaxyx()
    for sy in range(height - 1):
        row_index = int((y + sy) / scale)
        if row_index >= len(rows):
            break
        row = rows[row_index]
        for sx in range(width):
            column = int((x + sx) / scale)
            if column >= len(row):
                break
            cell = row[column]
            screen.addstr(sy, sx, cell.char, style(cell, pairs))


def viewer(screen, path):
    screen.keypad(True)
    rows = [[]]
    columns = 0
    filename = ""
    pairs = {}
    x = y = 0
    zoom = 1
    pending = path or ask_path(screen)
    while True:
        message = ""
        if pending:
            try:
                rows = read_art(pending)
                columns = max(len(row) for row in rows)
                filename = Path(pending).name
                x = y = 0
                pairs.clear()
            except (OSError, ValueError) as error:
                message = str(error)
            pending = None

        screen.erase()
        height, width = screen.getmaxyx()
        scale = ZOOM[zoom]
        max_x = ceil(columns * scale) - width
        max_y = ceil(len(rows) * scale) - (height - 1)
        x = max(0, min(x, max_x))
        y = max(0, min(y, max_y))
        draw_rows(screen, rows, x, y, scale, pairs)

        status = (f"{filename} {columns}x{len(rows)} {scale:.0%}  "
                  "Arrows: scroll  +/-  0: reset  Home  O: open  Q: quit")
        screen.addnstr(height - 1, 0, message or status, width - 1, curses.A_REVERSE)
        screen.refresh()
        key = screen.getch()
        if key in (ord("q"), ord("Q"), 27):
            return
        if key == curses.KEY_UP:
            y -= 1
        elif key == curses.KEY_DOWN:
            y += 1
        elif key == curses.KEY_LEFT:
            x -= 1
        elif key == curses.KEY_RIGHT:
            x += 1
        elif key == curses.KEY_HOME:
            x = y = 0
        elif key in (ord("+"), ord("=")):
            zoom = min(len(ZOOM) - 1, zoom + 1)
        elif key == ord("-"):
            zoom = max(0, zoom - 1)
        elif key == ord("0"):
            zoom = 1
        elif key in (ord("o"), ord("O")):
            pending = ask_path(screen)


def run(path=None):
    curses.wrapper(viewer, path)
