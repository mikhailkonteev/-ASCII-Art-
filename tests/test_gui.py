import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image

from ascii_art import editor, viewer
from ascii_art.ansi import read_art
from ascii_art.models import Cell, plain_text


class WindowTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = self.folder / "test.ansi"
        self.path.write_text("\x1b[91mAB\x1b[0m\nC", encoding="utf-8")
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)

    def test_view_and_zoom(self):
        app = viewer.Viewer(self.root)
        with patch("tkinter.filedialog.askopenfilename", return_value=self.path):
            app.open()
        area = app.display
        self.assertIn("test.ansi", self.root.title())
        self.assertEqual(area.rows[0][0].fg, (255, 0, 0))
        self.assertEqual(area.photo.width(), 20)
        self.assertEqual(area.photo.height(), 40)
        area.zoom(3)
        self.assertEqual(area.photo.width(), 26)
        area.zoom(-100)
        self.assertEqual(area.size, 3)
        area.scroll(SimpleNamespace(delta=-120))
        with patch("tkinter.messagebox.showerror") as error:
            app.open(self.folder / "missing")
            error.assert_called_once()

    def test_editor_mouse_and_history(self):
        app = editor.Editor(self.root, 5, 3)
        self.root.deiconify()
        self.root.update()
        canvas = app.display.canvas
        canvas.event_generate("<Button-1>", x=2, y=2)
        canvas.event_generate("<B1-Motion>", x=42, y=2)
        canvas.event_generate("<ButtonRelease-1>", x=42, y=2)
        self.assertEqual(plain_text(app.rows).splitlines()[0], "#####")
        app.undo()
        self.assertEqual(app.rows[0][0], Cell())
        app.redo()
        self.assertEqual(app.rows[0][0].char, "#")
        app.tool.set("Ластик")
        app.press(SimpleNamespace(x=22, y=2))
        self.assertEqual(app.rows[0][2], Cell())
        app.press(SimpleNamespace(x=300, y=2))
        self.assertIsNone(app.start)
        with patch("tkinter.messagebox.askyesno", return_value=False):
            app.close()
            app.new()
        self.assertTrue(app.dirty)

    def test_new_stroke_after_undo(self):
        app = editor.Editor(self.root, 3, 1)
        left = SimpleNamespace(x=1, y=1)
        right = SimpleNamespace(x=21, y=1)

        app.press(left)
        app.release(left)
        app.undo()
        app.press(right)
        app.release(right)
        app.redo()
        self.assertEqual(plain_text(app.rows), "  #")

    def test_cancel_dialogs(self):
        app = editor.Editor(self.root, 3, 1)
        with patch("tkinter.colorchooser.askcolor", return_value=(None, None)):
            app.pick("fg")
        self.assertEqual(app.fg, editor.WHITE)
        app.press(SimpleNamespace(x=1, y=1))
        with patch("tkinter.filedialog.asksaveasfilename", return_value=""):
            app.save_as()
        self.assertTrue(app.dirty)
        with patch("tkinter.messagebox.askyesno", return_value=True):
            app.new()
        self.assertFalse(app.dirty)
        self.assertEqual(plain_text(app.rows), "   ")

    def test_shapes_fill_and_colors(self):
        app = editor.Editor(self.root, 5, 5)
        with patch("tkinter.colorchooser.askcolor", return_value=((1, 2, 3), "#010203")):
            app.pick("fg")
            app.pick("bg")
        self.assertEqual(app.fg, (1, 2, 3))
        self.assertEqual(app.bg, (1, 2, 3))
        start = SimpleNamespace(x=1, y=1)
        end = SimpleNamespace(x=41, y=81)
        middle = SimpleNamespace(x=21, y=41)
        app.tool.set("Прямоугольник")
        app.press(start)
        app.drag(middle)
        app.release(end)
        self.assertEqual(app.rows[2][2], Cell())
        self.assertEqual(app.rows[2][4].char, "#")
        app.char.delete(0, "end")
        app.char.insert(0, "X")
        app.tool.set("Заливка")
        app.press(middle)
        app.press(middle)
        self.assertEqual(plain_text(app.rows[1:2]), "#XXX#")
        app.tool.set("Линия")
        app.press(start)
        app.release(end)
        self.assertEqual(app.rows[0][0].char, "X")
        self.assertEqual(app.rows[4][4].char, "X")

    def test_import_and_export(self):
        app = editor.Editor(self.root, 4, 3)
        app.open(self.path)
        self.assertEqual(app.rows[1], [Cell("C"), Cell()])
        for ext in (".ansi", ".txt", ".png", ".bmp"):
            path = self.folder / ("new" + ext)
            with patch("tkinter.filedialog.asksaveasfilename", return_value=path):
                app.save_as()
            if ext in (".png", ".bmp"):
                with Image.open(path) as image:
                    self.assertEqual(image.size, (20, 40))
                    self.assertEqual(image.format, ext[1:].upper())
                    self.assertGreater(len(image.getcolors()), 1)
            elif ext == ".ansi":
                self.assertEqual(read_art(path), app.rows)
            else:
                self.assertEqual(path.read_text().splitlines(), ["AB", "C "])
        app.open(path)
        self.assertEqual(len(app.rows), 3)
        self.assertEqual(len(app.rows[0]), 4)
        self.assertIsNotNone(app.rows[0][0].fg)

    def test_dialog_errors(self):
        app = editor.Editor(self.root, 4, 3)
        with patch("tkinter.messagebox.showerror") as error:
            app.open(self.folder / "missing.txt")
            with patch("tkinter.filedialog.asksaveasfilename", return_value="bad.xyz"):
                app.save_as()
            self.assertEqual(error.call_count, 2)
        with patch("tkinter.filedialog.askopenfilename", return_value=""):
            app.open()
        self.assertEqual(app.rows[0][0], Cell())

    def test_window_entry_points(self):
        with patch("tkinter.Tk", return_value=self.root), patch.object(self.root, "mainloop"):
            viewer.show_ascii_viewer(self.path)
            editor.run(self.path, 10, 4)
        self.assertIn("Редактор", self.root.title())
