"""
Make the picture that appears when someone shares the website link
(WhatsApp, Facebook, LinkedIn, X...). These apps look for an "og:image":
1200 x 630 pixels is the size they all handle well.

It uses a real CWG truck photo, darkened like the website's opening film,
with the official cream logo and one line of text.

How to run (needs: pip install pillow):
    python tools/make_share_image.py
Result:
    assets/share/cwg-auto-share.jpg
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

PROJECT = Path(__file__).resolve().parent.parent
PHOTO = PROJECT / "assets" / "images" / "truck-61-at-workshop.jpg"
LOGO = PROJECT / "assets" / "logo" / "cwg-auto-logo-cream.png"
OUT = PROJECT / "assets" / "share" / "cwg-auto-share.jpg"
FONTS = Path("C:/Windows/Fonts")

WIDTH, HEIGHT = 1200, 630
CREAM = (242, 239, 232)
GOLD = (201, 169, 110)


def main():
    # Fill the whole 1200 x 630 frame with the photo (cropping the edges).
    photo = Image.open(PHOTO).convert("RGB")
    picture = ImageOps.fit(photo, (WIDTH, HEIGHT), centering=(0.5, 0.55))

    # Darken it so the logo and text stand out, as on the website.
    picture = ImageEnhance.Color(picture).enhance(0.6)
    picture = ImageEnhance.Brightness(picture).enhance(0.45)

    # Darker still on the left, where the text goes.
    shade = Image.new("L", (WIDTH, HEIGHT))
    shade_draw = ImageDraw.Draw(shade)
    for x in range(WIDTH):
        # 200 (quite dark) on the far left, fading to 0 by two thirds across.
        strength = max(0, 200 - int(x / (WIDTH * 0.66) * 200))
        shade_draw.line([(x, 0), (x, HEIGHT)], fill=strength)
    picture.paste((10, 10, 11), mask=shade)

    # The official logo, top left.
    logo = Image.open(LOGO)
    logo_width = 330
    logo = logo.resize((logo_width, round(logo.height * logo_width / logo.width)), Image.LANCZOS)
    picture.paste(logo, (72, 72), logo)

    # Headline and details.
    draw = ImageDraw.Draw(picture)
    headline_font = ImageFont.truetype(str(FONTS / "georgiai.ttf"), 64)   # Georgia italic
    small_font = ImageFont.truetype(str(FONTS / "segoeui.ttf"), 26)
    draw.text((72, 300), "Minimise downtime.", font=headline_font, fill=CREAM)
    draw.text((72, 380), "Maximise performance.", font=headline_font, fill=GOLD)
    draw.text((72, 500), "Vehicle repairs & 24/7 roadside assistance", font=small_font, fill=CREAM)
    draw.text((72, 540), "Beaufort West, on the N1  ·  063 972 4186", font=small_font, fill=GOLD)

    OUT.parent.mkdir(exist_ok=True)
    picture.save(OUT, quality=85)
    print("Saved", OUT.relative_to(PROJECT))


if __name__ == "__main__":
    main()
