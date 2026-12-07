"""
Prepare the CWG Auto photos for the website.

What it does, step by step:
  1. Opens each original phone photo (they are big, 1-4 MB each).
  2. Turns it the right way up (phones store rotation as hidden data).
  3. Shrinks it so the longest side is at most 1600 pixels.
     Why: big photos make the website slow, especially on mobile data.
  4. Saves it as a JPEG with a clear, descriptive file name.
     Saving like this also drops the hidden "EXIF" data, which can
     include the GPS location where the photo was taken. We don't want
     to publish that.

How to run it (needs the Pillow library: `pip install pillow`):
    python tools/prepare_images.py "C:/path/to/folder/with/1.jpg..17.jpg"

The results go into assets/images/ in this project.
"""

import sys
from pathlib import Path

from PIL import Image, ImageOps

# The longest side of every web image, in pixels.
MAX_SIZE = 1600

# JPEG quality: 82 looks the same as the original to the eye
# but makes the file several times smaller.
JPEG_QUALITY = 82

# Original file name  ->  new descriptive file name.
# Descriptive names help Google understand the pictures (good for SEO).
# Left out on purpose because they are near-copies of photos we keep:
#   6.jpg  (truck 63 again, same as 3.jpg)
#   13.jpg and 15.jpg (the team photo again, same as 9.jpg)
NEW_NAMES = {
    "1.jpg": "cwg-roadside-assistance-at-dusk.jpg",
    "2.jpg": "truck-61-roadside-repair.jpg",
    "3.jpg": "truck-63-abnormal-load.jpg",
    "4.jpg": "electrical-wiring-repair.jpg",
    "5.jpg": "truck-engine-repair-under-cab.jpg",
    "7.jpg": "cwg-callout-truck-breakdown.jpg",
    "8.jpg": "overland-truck-service.jpg",
    "9.jpg": "cwg-team-smiling.jpg",
    "10.jpg": "engine-damage-diagnosis.jpg",
    "11.jpg": "gearbox-overhaul.jpg",
    "12.jpg": "truck-61-at-workshop.jpg",
    "14.jpg": "toyota-hilux-service.jpg",
    "16.jpg": "engine-overhaul.jpg",
    "17.jpg": "minibus-brake-repair.jpg",
}


def prepare_one(source_file, target_file):
    """Fix rotation, shrink and save one photo."""
    image = Image.open(source_file)

    # Apply the phone's rotation so the picture is upright.
    image = ImageOps.exif_transpose(image)

    # JPEG can't store transparency, so make sure it's plain RGB colour.
    image = image.convert("RGB")

    # thumbnail() shrinks the picture but keeps its shape (never stretches).
    image.thumbnail((MAX_SIZE, MAX_SIZE))

    # No exif= argument here, so the hidden data (incl. GPS) is not saved.
    image.save(target_file, "JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)


def main():
    if len(sys.argv) != 2:
        print("Usage: python tools/prepare_images.py <folder with the original photos>")
        sys.exit(1)

    source_folder = Path(sys.argv[1])
    # assets/images/ sits next to the tools/ folder.
    target_folder = Path(__file__).resolve().parent.parent / "assets" / "images"
    target_folder.mkdir(parents=True, exist_ok=True)

    for old_name, new_name in NEW_NAMES.items():
        source_file = source_folder / old_name
        if not source_file.exists():
            print("Skipping (not found):", source_file)
            continue
        target_file = target_folder / new_name
        prepare_one(source_file, target_file)
        size_kb = target_file.stat().st_size // 1024
        print(f"{old_name:7} -> {new_name}  ({size_kb} KB)")


if __name__ == "__main__":
    main()
