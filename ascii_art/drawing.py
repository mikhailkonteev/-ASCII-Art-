"""Рисование на символьном холсте."""


def line(rows, start, end, cell):
    x1, y1 = start
    x2, y2 = end
    dx = x2 - x1
    dy = y2 - y1
    # Делаем по шагу вдоль более длинной стороны, чтобы не было пробелов.
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps + 1):
        x = round(x1 + dx * i / steps)
        y = round(y1 + dy * i / steps)
        rows[y][x] = cell


def rectangle(rows, start, end, cell):
    x1, y1 = start
    x2, y2 = end
    line(rows, start, (x2, y1), cell)
    line(rows, start, (x1, y2), cell)
    line(rows, end, (x2, y1), cell)
    line(rows, end, (x1, y2), cell)


def fill(rows, start, cell):
    x, y = start
    old = rows[y][x]
    if old == cell:
        return
    pending = [start]
    while pending:
        x, y = pending.pop()
        if not (0 <= y < len(rows) and 0 <= x < len(rows[y])):
            continue
        if rows[y][x] == old:
            rows[y][x] = cell
            pending.extend([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)])
