import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from PIL import Image

from ascii_art.advanced import edge_char
from ascii_art.ansi import BASIC, encode, palette_color, parse, read_art
from ascii_art.cli import main
from ascii_art.converter import convert_frame
from ascii_art.export import render
from ascii_art.models import Cell, plain_text


class ColorTests(unittest.TestCase):
    def test_parse_standard_and_bright(self):
        rows = parse("\x1b[31;44mA\nB\x1b[39mC\x1b[49mD\x1b[92;103mE\x1b[mF")
        self.assertEqual(plain_text(rows), "A\nBCDEF")
        self.assertEqual(rows[0][0], Cell("A", BASIC[1], BASIC[4]))
        self.assertEqual(rows[1], [Cell("B", BASIC[1], BASIC[4]),
                                  Cell("C", None, BASIC[4]), Cell("D"),
                                  Cell("E", BASIC[10], BASIC[11]), Cell("F")])

    def test_truecolor(self):
        rows = [[Cell("@", (30, 70, 120), (5, 6, 7)), Cell("B"), Cell("!", (0, 0, 0))]]
        text = encode(rows)
        self.assertIn("\x1b[38;2;30;70;120m", text)
        self.assertEqual(parse(text), rows)
        self.assertEqual(render(rows).getpixel((0, 0)), (5, 6, 7))
        self.assertEqual(parse("\x1b[38;2;1m?"), [[Cell("?")]])

    def test_color_changes_and_reset(self):
        red = (255, 0, 0)
        rows = [[Cell("A", red), Cell("B", red), Cell("C")]]
        self.assertEqual(encode(rows, "256"), "\x1b[38;5;9mAB\x1b[0mC")
        self.assertEqual(parse(encode(rows, "256")), rows)

    def test_palette(self):
        self.assertEqual(palette_color(9), (255, 0, 0))
        self.assertEqual(palette_color(232), (8, 8, 8))
        self.assertEqual(palette_color(67), (95, 135, 175))
        rows = [[Cell("A", (96, 136, 176), (28, 28, 28))]]
        text = encode(rows, "256")
        self.assertIn("\x1b[38;5;67m", text)
        self.assertEqual(parse(text), [[Cell("A", (95, 135, 175), (28, 28, 28))]])

    def test_sobel(self):
        self.assertEqual(edge_char(5, 5, "."), ".")
        self.assertEqual(edge_char(0, 400, "."), "-")
        self.assertEqual(edge_char(400, 400, "."), "/")
        self.assertEqual(edge_char(-400, 400, "."), "\\")
        image = Image.new("RGB", (10, 5), (80, 80, 80))
        image.paste((100, 100, 100), (5, 0, 10, 5))
        rows = convert_frame(image, 10, 5, advanced=True)
        self.assertEqual(plain_text(rows).splitlines()[2], "    ||@@@@")

    def test_color_cli(self):
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            path = Path(folder) / "red.png"
            out = Path(folder) / "out.ansi"
            Image.new("RGB", (10, 6), (255, 0, 0)).save(path)
            args = ["-w", "5", "-H", "3", "--advanced", "--color"]
            code = main(["convert", str(path), str(out)] + args + ["truecolor"])
            self.assertEqual(code, 0)
            rows = read_art(out)
            self.assertEqual(rows[0][0].fg, (255, 0, 0))
            code = main(["batch", folder, folder] + args + ["256"])
            self.assertEqual(code, 0)
            self.assertEqual(read_art(path.with_suffix(".ansi")), rows)

    def test_auto_height(self):
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            path = Path(folder) / "wide.png"
            out = Path(folder) / "wide.txt"
            Image.new("RGB", (200, 100)).save(path)
            code = main(["convert", str(path), str(out), "-w", "40", "-H", "auto"])
            self.assertEqual(code, 0)
            self.assertEqual(len(read_art(out)), 10)
