"""Преобразование изображений в ASCII и ANSI."""

from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

from ascii_art.ansi import encode
from ascii_art.errors import AsciiArtError
from ascii_art.models import Cell


DENSITY_CHARS = " .:-=+*#%@"
SUPPORTED_EXTENSIONS = {".bmp", ".gif", ".jpeg", ".jpg", ".png", ".tif", ".tiff", ".webp"}


def validate_size(width, height):
    if width <= 0 or height <= 0:
        raise AsciiArtError("Width and height must be positive integers.")


def validate_chars(chars):
    if len(chars) < 2:
        raise AsciiArtError("Character ramp must contain at least two characters.")


def pixel_to_char(pixel, chars):
    index = round(pixel * (len(chars) - 1) / 255)
    return chars[index]


def convert_frame(image, width, height, chars=DENSITY_CHARS, invert=False,
                  color=False, advanced=False):
    """Преобразует изображение Pillow в строки ячеек."""
    if height is None:
        # В нашем шрифте ячейка вдвое выше своей ширины.
        height = max(1, round(width * image.height / image.width / 2))
    validate_size(width, height)
    validate_chars(chars)

    if invert:
        chars = chars[::-1]

    size = (width, height)
    gray = ImageOps.grayscale(image)
    if advanced:
        gray = ImageOps.autocontrast(gray)
    gray = gray.resize(size, Image.Resampling.LANCZOS)
    if advanced:
        from ascii_art.advanced import edge_char, gradients
        dx, dy = gradients(gray)
    if color:
        rgb = image.convert("RGB").resize(size, Image.Resampling.LANCZOS)

    rows = []
    for y in range(height):
        row = []
        for x in range(width):
            char = pixel_to_char(gray.getpixel((x, y)), chars)
            if advanced:
                char = edge_char(dx[y, x], dy[y, x], char)
            fg = rgb.getpixel((x, y)) if color else None
            row.append(Cell(char, fg))
        rows.append(row)
    return rows


def load_image(image_path, width, height, chars=DENSITY_CHARS, invert=False,
               color=False, advanced=False):
    """Читает изображение с диска и возвращает холст."""
    try:
        with Image.open(image_path) as image:
            return convert_frame(image, width, height, chars, invert, color, advanced)
    except FileNotFoundError as error:
        raise AsciiArtError(f"Input file not found: {image_path}") from error
    except UnidentifiedImageError as error:
        raise AsciiArtError(f"Input file is not a supported image: {image_path}") from error
    except OSError as error:
        raise AsciiArtError(f"Cannot read image '{image_path}': {error}") from error


def image_to_ascii(image_path, width, height, chars=DENSITY_CHARS,
                   invert=False, color="mono", advanced=False):
    use_color = color != "mono"
    rows = load_image(image_path, width, height, chars, invert, use_color, advanced)
    return encode(rows, color)


def save_ascii_art(ascii_art, output_path):
    output = Path(output_path)
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(ascii_art + "\n", encoding="utf-8")
    except OSError as error:
        raise AsciiArtError(f"Cannot write output file '{output_path}': {error}") from error


def convert_image(input_path, output_path, width, height, chars=DENSITY_CHARS,
                  invert=False, color="mono", advanced=False):
    text = image_to_ascii(input_path, width, height, chars, invert, color, advanced)
    save_ascii_art(text, output_path)
    return Path(output_path)


def find_images(input_dir):
    directory = Path(input_dir)
    if not directory.exists():
        raise AsciiArtError(f"Input directory not found: {input_dir}")
    if not directory.is_dir():
        raise AsciiArtError(f"Input path is not a directory: {input_dir}")

    images = []
    for path in directory.iterdir():
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            images.append(path)
    return sorted(images)


def batch_convert(input_dir, output_dir, width, height, chars=DENSITY_CHARS,
                  invert=False, color="mono", advanced=False):
    """Конвертирует файлы из одной папки и возвращает пути к результатам."""
    images = find_images(input_dir)
    if not images:
        raise AsciiArtError(f"No supported images found in: {input_dir}")

    output_directory = Path(output_dir)
    results = []
    suffix = ".txt" if color == "mono" else ".ansi"
    for image_path in images:
        output_path = output_directory / (image_path.stem + suffix)
        convert_image(
            image_path, output_path, width, height,
            chars=chars, invert=invert, color=color, advanced=advanced,
        )
        results.append(output_path)

    return results
