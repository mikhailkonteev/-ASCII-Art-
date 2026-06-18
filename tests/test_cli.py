import io
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

from PIL import Image

from ascii_art.cli import main, positive_int


class CliTests(unittest.TestCase):
    def create_test_image(self, path):
        image = Image.new("RGB", (2, 2), color=(120, 120, 120))
        image.save(path)

    def test_positive_int_accepts_positive_number(self):
        self.assertEqual(positive_int("12"), 12)

    def test_positive_int_rejects_zero(self):
        with self.assertRaises(Exception):
            positive_int("0")

    def test_convert_command_returns_success(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            image_path = temp_path / "image.png"
            output_path = temp_path / "out.txt"
            self.create_test_image(image_path)

            stdout = io.StringIO()
            with redirect_stdout(stdout):
                code = main([
                    "convert",
                    str(image_path),
                    str(output_path),
                    "--width",
                    "4",
                    "--height",
                    "3",
                ])

            self.assertEqual(code, 0)
            self.assertIn("ASCII art saved", stdout.getvalue())
            self.assertTrue(output_path.exists())

    def test_convert_command_handles_expected_error(self):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main([
                "convert",
                "missing.png",
                "out.txt",
                "--width",
                "4",
                "--height",
                "3",
            ])

        self.assertEqual(code, 1)
        self.assertIn("Error:", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

    def test_batch_command_returns_success(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_dir = temp_path / "images"
            output_dir = temp_path / "ascii"
            input_dir.mkdir()
            self.create_test_image(input_dir / "image.png")

            stdout = io.StringIO()
            with redirect_stdout(stdout):
                code = main([
                    "batch",
                    str(input_dir),
                    str(output_dir),
                    "--width",
                    "4",
                    "--height",
                    "3",
                ])

            self.assertEqual(code, 0)
            self.assertIn("Converted 1 image", stdout.getvalue())
            self.assertTrue((output_dir / "image.txt").exists())


if __name__ == "__main__":
    unittest.main()
