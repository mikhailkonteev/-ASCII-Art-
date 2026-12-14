import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

import cv2
import numpy as np

from ascii_art import video
from ascii_art.errors import AsciiArtError


class VideoTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = str(Path(folder.name) / "short.avi")
        codec = cv2.VideoWriter_fourcc(*"MJPG")
        writer = cv2.VideoWriter(self.path, codec, 10, (64, 48))
        self.assertTrue(writer.isOpened())
        for color in [(0, 0, 255), (0, 255, 0), (255, 0, 0)]:
            writer.write(np.full((48, 64, 3), color, dtype=np.uint8))
        writer.release()
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)

    def test_real_frames_and_controls(self):
        capture = cv2.VideoCapture(self.path)
        self.addCleanup(capture.release)
        player = video.Player(self.root, capture, 8, 4, True)
        self.assertEqual(player.fps, 10)
        self.assertGreater(player.display.rows[0][0].fg[0], 240)
        player.toggle()
        self.assertTrue(player.paused)
        self.assertIsNone(player.timer)
        player.seek(5)
        self.assertGreater(player.display.rows[0][0].fg[2], 240)
        player.seek(-5)
        self.assertEqual(player.frame, 1)
        player.toggle()
        self.assertGreater(player.display.rows[0][0].fg[1], 240)
        player.seek(5)
        self.root.after_cancel(player.timer)
        player.tick()
        self.assertTrue(player.paused)
        self.assertEqual(player.frame, 0)
        player.toggle()
        self.assertEqual(player.frame, 1)
        player.toggle()

    def test_launch_and_missing_video(self):
        with patch("tkinter.Tk", return_value=self.root):
            self.root.after(5, self.root.quit)
            video.run(self.path, 10, 5)
        with self.assertRaises(AsciiArtError):
            video.run(self.path + ".missing")
