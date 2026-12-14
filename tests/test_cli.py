import argparse
import io
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from ascii_art.cli import main, positive_int


class CliTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def create_test_image(self, path):
        Image.new("RGB", (2, 2), (120, 120, 120)).save(path)

    def test_positive_int_accepts_positive_number(self):
        self.assertEqual(positive_int("12"), 12)

    def test_positive_int_rejects_zero(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            positive_int("0")

    def test_convert_command_returns_success(self):
        image = self.folder / "image.png"
        output = self.folder / "out.txt"
        self.create_test_image(image)
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["convert", str(image), str(output), "--width", "4", "--height", "3"])
        self.assertEqual(code, 0)
        self.assertIn("ASCII art saved", stdout.getvalue())
        self.assertTrue(output.exists())

    def test_convert_command_handles_expected_error(self):
        missing = self.folder / "missing.png"
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main(["convert", str(missing), "out.txt", "-w", "4", "-H", "3"])
        self.assertEqual(code, 1)
        self.assertIn("Error:", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

    def test_batch_command_returns_success(self):
        images = self.folder / "images"
        output = self.folder / "ascii"
        images.mkdir()
        self.create_test_image(images / "image.png")
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["batch", str(images), str(output), "--width", "4", "--height", "3"])
        self.assertEqual(code, 0)
        self.assertIn("Converted 1 image", stdout.getvalue())
        self.assertTrue((output / "image.txt").exists())

    def test_cli_windows(self):
        with patch("ascii_art.viewer.show_ascii_viewer") as view:
            self.assertEqual(main(["view", "a.txt"]), 0)
            view.assert_called_once_with("a.txt")
        with patch("ascii_art.tui.run") as tui:
            self.assertEqual(main(["view", "--tui"]), 0)
            tui.assert_called_once_with(None)
        with patch("ascii_art.editor.run") as edit:
            self.assertEqual(main(["edit", "-w", "10"]), 0)
            edit.assert_called_once_with(None, 10, 30)
        with patch("ascii_art.video.run") as video:
            self.assertEqual(main(["video", "a.mp4", "--color"]), 0)
            video.assert_called_once_with("a.mp4", 80, 30, True)


if __name__ == "__main__":
    unittest.main()
