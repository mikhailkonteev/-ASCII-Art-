import tempfile
import unittest
from pathlib import Path

from PIL import Image

from ascii_art.converter import (
    batch_convert,
    convert_image,
    find_images,
    image_to_ascii,
    pixel_to_char,
    save_ascii_art,
    validate_chars,
    validate_size,
)
from ascii_art.errors import AsciiArtError


class ConverterTests(unittest.TestCase):
    def create_test_image(self, path, size=(2, 2)):
        image = Image.new("RGB", size)
        pixels = image.load()
        pixels[0, 0] = (0, 0, 0)
        pixels[1, 0] = (255, 255, 255)
        pixels[0, 1] = (128, 128, 128)
        pixels[1, 1] = (64, 64, 64)
        image.save(path)

    def test_pixel_to_char_uses_full_ramp(self):
        self.assertEqual(pixel_to_char(0, " .#"), " ")
        self.assertEqual(pixel_to_char(255, " .#"), "#")

    def test_validate_size_rejects_non_positive_values(self):
        with self.assertRaises(AsciiArtError):
            validate_size(0, 10)
        with self.assertRaises(AsciiArtError):
            validate_size(10, -1)

    def test_validate_chars_rejects_short_ramp(self):
        with self.assertRaises(AsciiArtError):
            validate_chars("@")

    def test_image_to_ascii_has_requested_dimensions(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            image_path = Path(temp_dir) / "source.png"
            self.create_test_image(image_path)

            ascii_art = image_to_ascii(image_path, width=4, height=3)
            lines = ascii_art.splitlines()

            self.assertEqual(len(lines), 3)
            self.assertTrue(all(len(line) == 4 for line in lines))

    def test_image_to_ascii_can_invert_mapping(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            image_path = Path(temp_dir) / "source.png"
            self.create_test_image(image_path)

            normal = image_to_ascii(image_path, width=2, height=2, chars=" @")
            inverted = image_to_ascii(
                image_path,
                width=2,
                height=2,
                chars=" @",
                invert=True,
            )

            self.assertNotEqual(normal, inverted)

    def test_image_to_ascii_reports_missing_file(self):
        with self.assertRaisesRegex(AsciiArtError, "Input file not found"):
            image_to_ascii("missing.png", width=2, height=2)

    def test_image_to_ascii_reports_not_an_image(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            text_path = Path(temp_dir) / "file.txt"
            text_path.write_text("not an image", encoding="utf-8")

            with self.assertRaisesRegex(
                AsciiArtError,
                "not a supported image",
            ):
                image_to_ascii(text_path, width=2, height=2)

    def test_save_ascii_art_creates_parent_directory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "nested" / "result.txt"

            save_ascii_art("abc", output_path)

            self.assertEqual(output_path.read_text(encoding="utf-8"), "abc\n")

    def test_convert_image_writes_output_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            image_path = temp_path / "source.png"
            output_path = temp_path / "result.txt"
            self.create_test_image(image_path)

            result = convert_image(image_path, output_path, width=2, height=2)

            self.assertEqual(result, output_path)
            self.assertTrue(output_path.exists())

    def test_find_images_filters_supported_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            self.create_test_image(temp_path / "one.png")
            self.create_test_image(temp_path / "two.jpg")
            (temp_path / "notes.txt").write_text("skip", encoding="utf-8")

            images = find_images(temp_path)

            self.assertEqual(
                [path.name for path in images],
                ["one.png", "two.jpg"],
            )

    def test_find_images_rejects_missing_directory(self):
        with self.assertRaisesRegex(
            AsciiArtError,
            "Input directory not found",
        ):
            find_images("missing-directory")

    def test_batch_convert_processes_supported_images(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_dir = temp_path / "input"
            output_dir = temp_path / "output"
            input_dir.mkdir()
            self.create_test_image(input_dir / "one.png")
            self.create_test_image(input_dir / "two.jpg")
            (input_dir / "skip.txt").write_text("skip", encoding="utf-8")

            outputs = batch_convert(input_dir, output_dir, width=2, height=2)

            self.assertEqual(
                [path.name for path in outputs],
                ["one.txt", "two.txt"],
            )
            self.assertTrue((output_dir / "one.txt").exists())
            self.assertTrue((output_dir / "two.txt").exists())

    def test_batch_convert_reports_empty_directory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaisesRegex(AsciiArtError, "No supported images"):
                batch_convert(
                    temp_dir,
                    Path(temp_dir) / "output",
                    width=2,
                    height=2,
                )


if __name__ == "__main__":
    unittest.main()
