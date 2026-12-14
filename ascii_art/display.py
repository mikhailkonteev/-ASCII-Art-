"""Область с прокруткой для просмотра и редактирования."""

import tkinter as tk
from tkinter import ttk

from PIL import ImageTk

from ascii_art.export import render


class Display:
    def __init__(self, root, size=10):
        self.size = size
        self.rows = [[]]
        self.info = ttk.Label(root, padding=6)
        self.info.pack(side="bottom", fill="x")
        frame = ttk.Frame(root)
        frame.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(frame, bg="#272a30", highlightthickness=0)
        xbar = ttk.Scrollbar(frame, orient="horizontal", command=self.canvas.xview)
        ybar = ttk.Scrollbar(frame, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=xbar.set, yscrollcommand=ybar.set)
        xbar.pack(side="bottom", fill="x")
        ybar.pack(side="right", fill="y")
        self.canvas.pack(fill="both", expand=True)
        self.picture = self.canvas.create_image(0, 0, anchor="nw")
        self.canvas.bind("<MouseWheel>", self.scroll)

    def scroll(self, event):
        self.canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")

    def show(self, rows):
        self.rows = rows
        self.photo = ImageTk.PhotoImage(render(rows, self.size), master=self.canvas)
        self.canvas.itemconfigure(self.picture, image=self.photo)
        self.canvas.configure(scrollregion=self.canvas.bbox(self.picture))
        width = max(len(row) for row in rows)
        self.info.configure(text=f"{width} × {len(rows)} символов    •    {self.size * 10}%")

    def zoom(self, delta):
        self.size = max(3, min(30, self.size + delta))
        self.show(self.rows)


def zoom_buttons(bar, display):
    ttk.Button(bar, text="−", width=4, command=lambda: display.zoom(-1)).pack(side="left")
    ttk.Button(bar, text="+", width=4, command=lambda: display.zoom(1)).pack(side="left")
