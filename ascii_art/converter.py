"""Core image-to-ASCII conversion logic.

This module contains no command-line or graphical interface imports. It can be
tested and reused independently from the application's UI layer.
"""

from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

from ascii_art.errors import AsciiArtError


DENSITY_CHARS = " .:-=+*#%@"
SUPPORTED_EXTENSIONS = {
    ".bmp",
    ".gif",
    ".jpeg",
    ".jpg",
    ".png",
    ".tif",
    ".tiff",
    ".webp",
}


def validate_size(width, height):
    """Validate target ASCII dimensions in characters."""
    if width <= 0 or height <= 0:
        raise AsciiArtError(
            "Width and height must be positive integers."
        )


def validate_chars(chars):
    """Validate the brightness-to-character ramp."""
    if len(chars) < 2:
        raise AsciiArtError(
            "Character ramp must contain at least two characters."
        )


def pixel_to_char(pixel, chars):
    """Map a grayscale pixel value from 0..255 to one character."""
    index = round(pixel * (len(chars) - 1) / 255)
    return chars[index]


def image_to_ascii(
    image_path,
    width,
    height,
    chars=DENSITY_CHARS,
    invert=False,
):
    """Convert an image file to an ASCII-art string.

    Args:
        image_path: Path to a source image.
        width: Result width in characters.
        height: Result height in characters.
        chars: Characters ordered from darkest to brightest.
        invert: Reverse the brightness mapping when True.

    Returns:
        Multiline string containing the generated ASCII art.
    """
    validate_size(width, height)
    validate_chars(chars)

    ramp = chars[::-1] if invert else chars

    try:
        with Image.open(image_path) as image:
            grayscale = ImageOps.grayscale(image)
            resized = grayscale.resize(
                (width, height),
                Image.Resampling.LANCZOS,
            )
            pixels = list(resized.getdata())
    except FileNotFoundError as error:
        raise AsciiArtError(
            f"Input file not found: {image_path}"
        ) from error
    except UnidentifiedImageError as error:
        raise AsciiArtError(
            f"Input file is not a supported image: {image_path}"
        ) from error
    except OSError as error:
        raise AsciiArtError(
            f"Cannot read image '{image_path}': {error}"
        ) from error

    lines = []
    for row_start in range(0, len(pixels), width):
        row = pixels[row_start:row_start + width]
        lines.append("".join(pixel_to_char(pixel, ramp) for pixel in row))

    return "\n".join(lines)


def save_ascii_art(ascii_art, output_path):
    """Save ASCII art text to a UTF-8 file."""
    output = Path(output_path)
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(ascii_art + "\n", encoding="utf-8")
    except OSError as error:
        raise AsciiArtError(
            f"Cannot write output file '{output_path}': {error}"
        ) from error


def convert_image(
    input_path,
    output_path,
    width,
    height,
    chars=DENSITY_CHARS,
    invert=False,
):
    """Convert one image and write the resulting ASCII art to a file."""
    ascii_art = image_to_ascii(
        input_path,
        width,
        height,
        chars=chars,
        invert=invert,
    )
    save_ascii_art(ascii_art, output_path)
    return Path(output_path)


def find_images(input_dir):
    """Return supported image files from a directory in deterministic order."""
    directory = Path(input_dir)
    if not directory.exists():
        raise AsciiArtError(f"Input directory not found: {input_dir}")
    if not directory.is_dir():
        raise AsciiArtError(f"Input path is not a directory: {input_dir}")

    return sorted(
        path for path in directory.iterdir()
        if (
            path.is_file()
            and path.suffix.lower() in SUPPORTED_EXTENSIONS
        )
    )


def batch_convert(
    input_dir,
    output_dir,
    width,
    height,
    chars=DENSITY_CHARS,
    invert=False,
):
    """Convert all supported images from one directory to text files."""
    images = find_images(input_dir)
    if not images:
        raise AsciiArtError(f"No supported images found in: {input_dir}")

    output_directory = Path(output_dir)
    results = []
    for image_path in images:
        output_path = output_directory / f"{image_path.stem}.txt"
        convert_image(
            image_path,
            output_path,
            width,
            height,
            chars=chars,
            invert=invert,
        )
        results.append(output_path)

    return results
