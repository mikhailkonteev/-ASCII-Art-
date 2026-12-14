"""Графический просмотрщик обычного и цветного текста."""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from ascii_art.ansi import read_art
from ascii_art.display import Display, zoom_buttons


class Viewer:
    def __init__(self, root):
        self.root = root
        root.title("ASCII Art • Просмотр")
        root.geometry("920x680")
        bar = ttk.Frame(root, padding=8)
        bar.pack(fill="x")
        ttk.Button(bar, text="Открыть", command=self.open).pack(side="left", padx=4)
        self.display = Display(root)
        zoom_buttons(bar, self.display)

    def open(self, path=None):
        if not path:
            path = filedialog.askopenfilename(filetypes=[
                ("ASCII / ANSI", "*.txt *.asc *.ans *.ansi"), ("Все файлы", "*.*")
            ])
        if not path:
            return
        try:
            self.display.show(read_art(path))
            self.root.title(f"ASCII Art • {Path(path).name}")
        except (OSError, ValueError) as error:
            messagebox.showerror("Ошибка открытия", str(error))


def show_ascii_viewer(path=None):
    root = tk.Tk()
    viewer = Viewer(root)
    viewer.open(path)
    root.mainloop()
