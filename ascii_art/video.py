"""Видео без звука. Tkinter вызывает следующий кадр по таймеру."""

from time import perf_counter
import tkinter as tk
from tkinter import ttk

import cv2
from PIL import Image

from ascii_art.converter import convert_frame
from ascii_art.display import Display
from ascii_art.errors import AsciiArtError


class Player:
    def __init__(self, root, capture, width, height, color):
        self.root = root
        self.capture = capture
        self.width = width
        self.height = height
        self.color = color
        self.fps = capture.get(cv2.CAP_PROP_FPS)
        if not 0 < self.fps <= 240:
            self.fps = 25
        self.total = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        self.frame = 0
        self.timer = None
        self.paused = False
        root.title("ASCII Art • Видео")
        root.geometry("920x720")
        bar = ttk.Frame(root, padding=8)
        bar.pack(fill="x")
        self.button = ttk.Button(bar, text="Пауза", command=self.toggle)
        self.button.pack(side="left")
        ttk.Button(bar, text="−5 с", command=lambda: self.seek(-5)).pack(side="left")
        ttk.Button(bar, text="+5 с", command=lambda: self.seek(5)).pack(side="left")
        self.time = ttk.Label(bar, padding=6)
        self.time.pack(side="left")
        self.display = Display(root, size=9)
        root.bind("<space>", lambda event: self.toggle())
        root.bind("<Left>", lambda event: self.seek(-5))
        root.bind("<Right>", lambda event: self.seek(5))
        self.tick()

    def tick(self):
        self.timer = None
        start = perf_counter()
        ok, frame = self.capture.read()
        if not ok:
            self.paused = True
            self.button.configure(text="Сначала")
            self.frame = 0
            self.capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
            return
        # Уменьшаем кадр до перевода в RGB, чтобы успевать за частотой видео.
        small = cv2.resize(frame, (self.width, self.height), interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        rows = convert_frame(Image.fromarray(rgb), self.width, self.height,
                             color=self.color)
        self.display.show(rows)
        self.time.configure(text=f"{self.frame / self.fps:.1f} с  •  {self.fps:g} FPS")
        self.frame += 1
        if not self.paused:
            # Вычитаем время, уже потраченное на чтение и рисование.
            delay = 1 / self.fps - (perf_counter() - start)
            self.timer = self.root.after(max(1, round(delay * 1000)), self.tick)

    def toggle(self):
        self.paused = not self.paused
        if self.paused:
            self.root.after_cancel(self.timer)
            self.timer = None
            self.button.configure(text="Продолжить")
        else:
            self.button.configure(text="Пауза")
            self.tick()

    def seek(self, seconds):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
        target = max(0, self.frame - 1 + round(seconds * self.fps))
        if self.total > 0:
            target = min(target, self.total - 1)
        self.frame = target
        self.capture.set(cv2.CAP_PROP_POS_FRAMES, target)
        self.tick()


def run(path, width=80, height=30, color=False):
    capture = cv2.VideoCapture(str(path))
    try:
        if not capture.isOpened():
            raise AsciiArtError(f"Не удалось открыть видео: {path}")
        root = tk.Tk()
        Player(root, capture, width, height, color)
        root.mainloop()
    finally:
        capture.release()
