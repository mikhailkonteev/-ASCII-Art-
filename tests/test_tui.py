import curses
import unittest
from unittest.mock import Mock, patch

from ascii_art import tui
from ascii_art.ansi import parse
from ascii_art.models import Cell


class TerminalTests(unittest.TestCase):
    def test_scrolling_zoom_and_open(self):
        screen = Mock()
        screen.getmaxyx.return_value = (3, 3)
        screen.getch.side_effect = [
            curses.KEY_RIGHT, curses.KEY_DOWN, curses.KEY_LEFT, curses.KEY_UP,
            ord("+"), ord("-"), ord("-"), ord("0"), curses.KEY_HOME,
            ord("o"), ord("q")
        ]
        screen.getstr.return_value = b'"test.ansi"'
        drawing = parse("abcd\nefgh\nijkl")
        with patch("ascii_art.tui.read_art", return_value=drawing) as read:
            with patch("curses.echo"), patch("curses.noecho"):
                tui.viewer(screen, "file.txt")
        read.assert_called_with("test.ansi")
        # Первые символы на экране после смещения вправо и вниз.
        first = [call.args[2] for call in screen.addstr.call_args_list
                 if call.args[:2] == (0, 0) and len(call.args) == 4]
        self.assertEqual(first[:5], ["a", "b", "f", "e", "a"])
        status = [call.args[2] for call in screen.addnstr.call_args_list]
        self.assertIn("200%", status[5])
        self.assertIn("50%", status[7])
        self.assertIn("100%", status[8])

    def test_missing_file(self):
        screen = Mock()
        screen.getmaxyx.return_value = (10, 40)
        screen.getch.return_value = ord("q")
        with patch("ascii_art.tui.read_art", side_effect=OSError("bad file")):
            tui.viewer(screen, "bad.ansi")
        self.assertEqual(screen.addnstr.call_args.args[2], "bad file")
        with patch("curses.wrapper") as wrapper:
            tui.run("test.txt")
            wrapper.assert_called_once_with(tui.viewer, "test.txt")

    def test_colors(self):
        pairs = {}
        red = Cell("A", (255, 0, 0))
        with patch("curses.has_colors", return_value=True), \
             patch("curses.COLORS", 256, create=True), \
             patch("curses.COLOR_PAIRS", 2, create=True), \
             patch("curses.init_pair") as init, \
             patch("curses.color_pair", return_value=42):
            self.assertEqual(tui.style(red, pairs), 42)
            self.assertEqual(tui.style(red, pairs), 42)
            init.assert_called_once_with(1, 9, curses.COLOR_BLACK)
            self.assertEqual(tui.style(Cell("B", (0, 0, 255)), pairs), 0)
        with patch("curses.COLORS", 8, create=True):
            self.assertEqual(tui.color_number(red.fg, 7), 1)
