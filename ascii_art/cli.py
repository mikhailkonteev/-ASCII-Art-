"""Command-line interface for the ASCII art converter."""

import argparse
import sys
import traceback

from ascii_art.converter import DENSITY_CHARS, batch_convert, convert_image
from ascii_art.errors import AsciiArtError


def positive_int(value):
    """Argparse type for positive integer dimensions."""
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be an integer") from error
    if number <= 0:
        raise argparse.ArgumentTypeError("must be positive")
    return number


def convert_command(args):
    """Run single-image conversion from parsed CLI arguments."""
    output_path = convert_image(
        args.input,
        args.output,
        args.width,
        args.height,
        chars=args.chars,
        invert=args.invert,
    )
    print(f"ASCII art saved to {output_path}")


def batch_command(args):
    """Run directory batch conversion from parsed CLI arguments."""
    output_paths = batch_convert(
        args.input_dir,
        args.output_dir,
        args.width,
        args.height,
        chars=args.chars,
        invert=args.invert,
    )
    print(f"Converted {len(output_paths)} image(s):")
    for output_path in output_paths:
        print(f"  {output_path}")


def view_command(args):
    """Open the graphical viewer from parsed CLI arguments."""
    from ascii_art.viewer import show_ascii_viewer

    show_ascii_viewer(args.file)


def add_ascii_options(parser):
    """Attach common ASCII conversion options to a subparser."""
    parser.add_argument(
        "--width",
        "-w",
        type=positive_int,
        required=True,
        help="result width in characters",
    )
    parser.add_argument(
        "--height",
        "-H",
        type=positive_int,
        required=True,
        help="result height in characters",
    )
    parser.add_argument(
        "--chars",
        default=DENSITY_CHARS,
        help="characters ordered from darkest to brightest",
    )
    parser.add_argument(
        "--invert",
        action="store_true",
        help="reverse brightness mapping",
    )


def build_parser():
    """Build the top-level argument parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Convert color images to grayscale ASCII art and view ASCII files."
        ),
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="show traceback for unexpected errors",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    convert = subparsers.add_parser(
        "convert",
        help="convert one image to ASCII art",
    )
    convert.add_argument("input", help="source image path")
    convert.add_argument("output", help="output text file path")
    add_ascii_options(convert)
    convert.set_defaults(func=convert_command)

    batch = subparsers.add_parser(
        "batch",
        help="convert all supported images from a directory",
    )
    batch.add_argument("input_dir", help="directory with source images")
    batch.add_argument("output_dir", help="directory for generated text files")
    add_ascii_options(batch)
    batch.set_defaults(func=batch_command)

    view = subparsers.add_parser("view", help="open a simple ASCII art viewer")
    view.add_argument("file", nargs="?", help="ASCII text file path")
    view.set_defaults(func=view_command)

    return parser


def main(argv=None):
    """Application entry point used by main.py and tests."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        args.func(args)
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
