"""Команды для конвертации, просмотра и редактирования рисунков."""

import argparse
import sys
import traceback

from ascii_art.converter import DENSITY_CHARS, batch_convert, convert_image
from ascii_art.errors import AsciiArtError


def positive_int(value):
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be an integer") from error
    if number <= 0:
        raise argparse.ArgumentTypeError("must be positive")
    return number


def image_height(value):
    if value == "auto":
        return None
    return positive_int(value)


def add_conversion_options(parser):
    parser.add_argument("-w", "--width", type=positive_int, required=True,
                        help="width in characters")
    parser.add_argument("-H", "--height", type=image_height, required=True,
                        help="height in characters or auto to keep proportions")
    parser.add_argument("--chars", default=DENSITY_CHARS,
                        help="characters ordered from darkest to brightest")
    parser.add_argument("--invert", action="store_true", help="reverse brightness mapping")
    parser.add_argument("--advanced", action="store_true", help="highlight edges")
    parser.add_argument("--color", choices=["mono", "256", "truecolor"],
                        default="mono", help="ANSI color mode")


def build_parser():
    parser = argparse.ArgumentParser(description="ASCII and ANSI art converter")
    parser.add_argument("--debug", action="store_true", help="show traceback on error")
    commands = parser.add_subparsers(dest="command", required=True)

    convert = commands.add_parser("convert", help="convert one image")
    convert.add_argument("input", help="source image")
    convert.add_argument("output", help="output text file")
    add_conversion_options(convert)

    batch = commands.add_parser("batch", help="convert a directory of images")
    batch.add_argument("input_dir", help="directory with images")
    batch.add_argument("output_dir", help="output directory")
    add_conversion_options(batch)

    view = commands.add_parser("view", help="open an ASCII or ANSI file")
    view.add_argument("file", nargs="?")
    view.add_argument("--tui", action="store_true", help="use curses in terminal")

    edit = commands.add_parser("edit", help="draw or edit ASCII art")
    edit.add_argument("file", nargs="?", help="text, ANSI file or image")

    video = commands.add_parser("video", help="play a video as ASCII art")
    video.add_argument("file")
    video.add_argument("--color", action="store_true", help="show original colors")

    for command in (edit, video):
        command.add_argument("-w", "--width", type=positive_int, default=80)
        command.add_argument("-H", "--height", type=positive_int, default=30)

    return parser


def run_command(args):
    if args.command == "convert":
        path = convert_image(
            args.input, args.output, args.width, args.height,
            chars=args.chars, invert=args.invert, color=args.color, advanced=args.advanced,
        )
        print(f"ASCII art saved to {path}")

    elif args.command == "batch":
        paths = batch_convert(
            args.input_dir, args.output_dir, args.width, args.height,
            chars=args.chars, invert=args.invert, color=args.color, advanced=args.advanced,
        )
        print(f"Converted {len(paths)} image(s):")
        for path in paths:
            print(f"  {path}")

    elif args.command == "view":
        if args.tui:
            from ascii_art import tui
            tui.run(args.file)
        else:
            from ascii_art.viewer import show_ascii_viewer
            show_ascii_viewer(args.file)

    elif args.command == "edit":
        from ascii_art import editor
        editor.run(args.file, args.width, args.height)

    elif args.command == "video":
        from ascii_art import video
        video.run(args.file, args.width, args.height, args.color)


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        run_command(args)
    except AsciiArtError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except Exception as error:
        if args.debug:
            traceback.print_exc()
        else:
            print(f"Unexpected error: {error}", file=sys.stderr)
            print("Run with --debug to show the traceback.", file=sys.stderr)
        return 1
    return 0
