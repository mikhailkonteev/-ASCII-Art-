"""Редактор ASCII и ANSI на Tkinter."""

from pathlib import Path
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, ttk

from ascii_art import drawing
from ascii_art.ansi import read_art
from ascii_art.converter import SUPPORTED_EXTENSIONS, load_image
from ascii_art.display import Display, zoom_buttons
from ascii_art.errors import AsciiArtError
from ascii_art.export import BLACK, WHITE, save
from ascii_art.models import Cell, blank


TOOLS = ["Карандаш", "Ластик", "Заливка", "Линия", "Прямоугольник"]


class Editor:
    def __init__(self, root, width=80, height=30):
        self.root = root
        root.title("ASCII Art • Редактор")
        root.geometry("960x740")
        self.width = width
        self.height = height
        self.fg = WHITE
        self.bg = BLACK
        root.protocol("WM_DELETE_WINDOW", self.close)

        bar = self.create_toolbar()
        self.display = Display(root)
        zoom_buttons(bar, self.display)
        canvas = self.display.canvas
        canvas.configure(cursor="crosshair")
        canvas.bind("<Button-1>", self.press)
        canvas.bind("<B1-Motion>", self.drag)
        canvas.bind("<ButtonRelease-1>", self.release)
        self.reset(blank(width, height))

    def create_toolbar(self):
        bar = ttk.Frame(self.root, padding=6)
        bar.pack(fill="x")
        for label, action in [("Новый", self.new), ("Открыть", self.open),
                              ("Сохранить как…", self.save_as),
                              ("Отменить", self.undo), ("Повторить", self.redo)]:
            ttk.Button(bar, text=label, command=action).pack(side="left", padx=3)

        tools = ttk.Frame(self.root, padding=6)
        tools.pack(fill="x")
        self.tool = ttk.Combobox(tools, values=TOOLS, state="readonly", width=18)
        self.tool.current(0)
        self.tool.pack(side="left")
        ttk.Label(tools, text="Символ").pack(side="left", padx=6)
        self.char = ttk.Entry(tools, width=4)
        self.char.insert(0, "#")
        self.char.pack(side="left")
        self.ink = tk.Button(tools, text="Текст", command=lambda: self.pick("fg"))
        self.paper = tk.Button(tools, text="Фон", command=lambda: self.pick("bg"))
        self.ink.pack(side="left", padx=6)
        self.paper.pack(side="left")
        self.update_colors()
        return bar

    def update_colors(self):
        for button, color in [(self.ink, self.fg), (self.paper, self.bg)]:
            text = "black" if sum(color) > 380 else "white"
            button.configure(bg="#%02x%02x%02x" % color, fg=text)

    def pick(self, name):
        color, _ = colorchooser.askcolor(parent=self.root)
        if color is None:
            return
        color = tuple(map(int, color))
        if name == "fg":
            self.fg = color
        else:
            self.bg = color
        self.update_colors()

    def can_leave(self):
        return not self.dirty or messagebox.askyesno(
            "Редактор", "Закрыть рисунок без сохранения изменений?"
        )

    def close(self):
        if self.can_leave():
            self.root.destroy()

    def reset(self, rows):
        self.rows = rows
        self.past = []
        self.future = []
        self.dirty = False
        self.start = None
        self.display.show(rows)

    def new(self):
        if self.can_leave():
            self.reset(blank(self.width, self.height))

    def open(self, path=None):
        path = path or filedialog.askopenfilename()
        if not path or not self.can_leave():
            return
        try:
            if Path(path).suffix.lower() in SUPPORTED_EXTENSIONS:
                rows = load_image(path, self.width, self.height, color=True)
            else:
                rows = read_art(path)
                # Для рисования все строки должны быть одной длины.
                width = max(1, max(len(row) for row in rows))
                for row in rows:
                    row.extend([Cell()] * (width - len(row)))
            self.reset(rows)
        except (OSError, ValueError, AsciiArtError) as error:
            messagebox.showerror("Ошибка открытия", str(error))

    def save_as(self):
        path = filedialog.asksaveasfilename(defaultextension=".ansi", filetypes=[
            ("ANSI", "*.ansi"), ("Текст без цвета", "*.txt"),
            ("PNG", "*.png"), ("BMP", "*.bmp")
        ])
        if not path:
            return
        try:
            save(self.rows, path)
            self.dirty = False
        except (OSError, AsciiArtError) as error:
            messagebox.showerror("Ошибка записи", str(error))

    def restore(self, source, target):
        if not source:
            return
        target.append(self.rows)
        self.rows = source.pop()
        self.start = None
        self.dirty = True
        self.display.show(self.rows)

    def undo(self):
        self.restore(self.past, self.future)

    def redo(self):
        self.restore(self.future, self.past)

    def point(self, event):
        canvas = self.display.canvas
        x = int(canvas.canvasx(event.x) // self.display.size)
        y = int(canvas.canvasy(event.y) // (2 * self.display.size))
        if 0 <= y < len(self.rows) and 0 <= x < len(self.rows[y]):
            return x, y
        return None

    def press(self, event):
        self.start = self.point(event)
        if self.start is None:
            return
        # Ячейки неизменяемые, поэтому достаточно копии каждой строки.
        self.past.append([row.copy() for row in self.rows])
        if len(self.past) > 50:
            self.past.pop(0)
        self.future.clear()
        self.dirty = True
        tool = self.tool.get()
        if tool == "Ластик":
            self.brush = Cell()
        else:
            char = self.char.get() or " "
            self.brush = Cell(char[0], self.fg, self.bg)

        if tool == "Заливка":
            drawing.fill(self.rows, self.start, self.brush)
            self.start = None
            self.display.show(self.rows)
        else:
            self.drag(event)

    def drag(self, event):
        end = self.point(event)
        if self.start is None or end is None:
            return
        tool = self.tool.get()
        if tool in ("Линия", "Прямоугольник"):
            # Убираем предыдущий контур, пока мышь двигается.
            self.rows = [row.copy() for row in self.past[-1]]

        if tool == "Прямоугольник":
            drawing.rectangle(self.rows, self.start, end, self.brush)
        else:
            drawing.line(self.rows, self.start, end, self.brush)
        if tool in ("Карандаш", "Ластик"):
            self.start = end
        self.display.show(self.rows)

    def release(self, event):
        self.drag(event)
        self.start = None


def run(path=None, width=80, height=30):
    root = tk.Tk()
    editor = Editor(root, width, height)
    if path:
        editor.open(path)
    root.mainloop()
