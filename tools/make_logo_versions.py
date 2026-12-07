"""
Make the logo files the website needs from the official logo.

The official logo (assets/logo/cwg-auto-logo-original.svg) is dark lettering
on a see-through background. Inside the SVG is really a PNG picture, so we
take that picture out and save:
  assets/logo/cwg-auto-logo-dark.png   dark logo, for light backgrounds
  assets/logo/cwg-auto-logo-cream.png  cream logo, for the dark website header
Both are trimmed so there is no empty space around the letters.

How to run (needs: pip install pillow):
    python tools/make_logo_versions.py
"""

import base64
import io
import re
from pathlib import Path

from PIL import Image

PROJECT = Path(__file__).resolve().parent.parent
LOGO_FOLDER = PROJECT / "assets" / "logo"
ORIGINAL = LOGO_FOLDER / "cwg-auto-logo-original.svg"
CREAM = (242, 239, 232)   # the same cream as the website text (#f2efe8)


def read_picture_inside_svg(svg_path):
    """The SVG holds the logo as base64 text: decode it back into a picture."""
    svg_text = svg_path.read_text(encoding="utf-8")
    base64_text = re.search(r'base64,([^"]+)"', svg_text).group(1)
    return Image.open(io.BytesIO(base64.b64decode(base64_text))).convert("RGBA")


def trim_empty_edges(picture):
    """Cut away the fully see-through border around the letters."""
    alpha = picture.getchannel("A")
    return picture.crop(alpha.getbbox())


def recolour(picture, colour):
    """Same shape (we keep the see-through mask), new colour."""
    solid = Image.new("RGBA", picture.size, colour + (255,))
    solid.putalpha(picture.getchannel("A"))
    return solid


def main():
    logo = trim_empty_edges(read_picture_inside_svg(ORIGINAL))
    logo.save(LOGO_FOLDER / "cwg-auto-logo-dark.png", optimize=True)
    recolour(logo, CREAM).save(LOGO_FOLDER / "cwg-auto-logo-cream.png", optimize=True)
    print("Saved dark and cream logos,", logo.size[0], "x", logo.size[1], "pixels")


if __name__ == "__main__":
    main()
