"""
Make the CWG Auto promo video from the REAL photos in assets/images.

The style copies the AI concept video the owner liked (dark website in a
browser window, gold accents, big italic headings, a photo on the right).
The difference: every photo is a real CWG Auto photo.

How it works, step by step:
  1. For every frame (24 per second) we draw a picture with Pillow:
     the browser window, the text and the photo for that moment.
  2. The photo zooms in slowly ("Ken Burns" effect) and the text slides
     up and fades in, so it looks like motion.
  3. Between scenes, one picture fades into the next.
  4. All frames are sent to ffmpeg, which turns them into an MP4 file.

How to run it (needs: pip install pillow imageio-ffmpeg):
    python tools/make_promo_video.py
Result: video/cwg-promo.mp4 (16:9, for the website, YouTube, LinkedIn).
"""

import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parent.parent
PHOTOS = PROJECT / "assets" / "images"
OUTPUT = PROJECT / "video" / "cwg-promo.mp4"

# ---------- Video settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 24
SCENE_SECONDS = 3.6      # how long each scene is on screen
FADE_SECONDS = 0.6       # how long one scene takes to fade into the next
FINAL_SECONDS = 4.4      # the closing scene stays a bit longer

# ---------- Colours (from the concept video) ----------
PAGE_BG = (20, 21, 24)       # dark area around the browser window
WINDOW_BG = (27, 28, 31)     # the website's background
BAR_BG = (38, 39, 43)        # browser tab bar
WHITE = (240, 240, 242)
GREY = (160, 163, 170)
GOLD = (217, 164, 65)

# ---------- Fonts (these come with Windows) ----------
FONTS = Path("C:/Windows/Fonts")


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


TITLE_FONT = font("georgiaz.ttf", 54)      # Georgia bold italic
FINAL_FONT = font("georgiaz.ttf", 50)
LABEL_FONT = font("seguisb.ttf", 15)       # Segoe UI semibold
BODY_FONT = font("segoeui.ttf", 19)
SMALL_FONT = font("segoeui.ttf", 14)
LOGO_FONT = font("seguibl.ttf", 34)        # Segoe UI Black, for "CWG"
LOGO_SMALL = font("seguisb.ttf", 10)

# ---------- The scenes ----------
# "focus" says which part of the photo matters (0..1 across, 0..1 down),
# so the crop keeps people's faces in the picture.
SCENES = [
    {
        "photo": "engine-overhaul.jpg", "focus": (0.5, 0.45),
        "label": "CWG Auto (Pty) Ltd",
        "title": ["Our Approach", "To Every Service"],
        "body": ["Fast, honest, reliable work", "on every vehicle that rolls in."],
        "typewriter": True,
    },
    {
        "photo": "truck-engine-repair-under-cab.jpg", "focus": (0.62, 0.45),
        "label": "Diagnostics & Repairs",
        "title": ["Diagnostics &", "Repairs"],
        "bullets": ["Engine overhauls", "Electrical fault-finding", "Brakes, clutch & suspension"],
    },
    {
        "photo": "cwg-roadside-assistance-at-dusk.jpg", "focus": (0.62, 0.55),
        "label": "Emergency response",
        "title": ["24/7 N1", "Roadside Assistance"],
        "body": ["Emergency breakdown response along", "the Karoo N1 for cars, bakkies, buses", "and heavy fleet vehicles."],
    },
    {
        "photo": "cwg-team-smiling.jpg", "focus": (0.5, 0.52),
        "label": "Our team",
        "title": ["Fleet & Workshop", "Capacity"],
        "body": ["Multi-bay Beaufort West workshop,", "vehicle lifts, and a 100% black", "youth-owned local technical team."],
    },
]
FINAL_SCENE = {"photo": "truck-61-at-workshop.jpg", "focus": (0.55, 0.5)}

MENU = ["Home", "Services", "Roadside", "Fleet", "Contact"]


# =====================================================================
# Small helpers
# =====================================================================

def ease_out(progress):
    """Fast at the start, gentle at the end. Makes movement feel natural."""
    progress = max(0.0, min(1.0, progress))
    return 1 - (1 - progress) ** 3


def load_photo(name):
    return Image.open(PHOTOS / name).convert("RGB")


def ken_burns(photo, box_w, box_h, focus, zoom):
    """Cut a box_w x box_h picture out of the photo, zoomed in by `zoom`
    (1.0 = no zoom) around the `focus` point."""
    target_ratio = box_w / box_h
    photo_w, photo_h = photo.size

    # 1. The biggest crop with the right shape.
    if photo_w / photo_h > target_ratio:
        crop_h = photo_h
        crop_w = photo_h * target_ratio
    else:
        crop_w = photo_w
        crop_h = photo_w / target_ratio

    # 2. Zooming in = cutting out a smaller piece.
    crop_w /= zoom
    crop_h /= zoom

    # 3. Centre it on the focus point, but never go past the photo's edges.
    centre_x = focus[0] * photo_w
    centre_y = focus[1] * photo_h
    left = min(max(centre_x - crop_w / 2, 0), photo_w - crop_w)
    top = min(max(centre_y - crop_h / 2, 0), photo_h - crop_h)

    piece = photo.crop((left, top, left + crop_w, top + crop_h))
    return piece.resize((box_w, box_h), Image.BICUBIC)


def fit_title_font(draw, lines, max_width):
    """Start at size 54 and go down until the longest line fits."""
    size = 54
    while size > 30:
        title_font = font("georgiaz.ttf", size)
        widest = max(draw.textlength(line, font=title_font) for line in lines)
        if widest <= max_width:
            return title_font
        size -= 2
    return font("georgiaz.ttf", size)


def rounded_mask(size, radius):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, fill=255)
    return mask


def draw_text_faded(frame, position, text, text_font, colour, opacity, rise):
    """Draw text that fades in (opacity 0..1) while sliding up by `rise` pixels."""
    if opacity <= 0:
        return
    layer = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    x, y = position
    alpha = int(255 * opacity)
    ImageDraw.Draw(layer).text((x, y + rise), text, font=text_font, fill=colour + (alpha,))
    frame.alpha_composite(layer)


def draw_logo(draw, x, y, scale=1.0):
    """The CWG / — AUTO — wordmark from the letterhead (drawn with text,
    until we have the real logo file)."""
    logo_font = font("seguibl.ttf", int(34 * scale)) if scale != 1.0 else LOGO_FONT
    small_font = font("seguisb.ttf", int(10 * scale)) if scale != 1.0 else LOGO_SMALL
    draw.text((x, y), "CWG", font=logo_font, fill=WHITE)
    logo_w = draw.textlength("CWG", font=logo_font)
    auto_w = draw.textlength("A U T O", font=small_font)
    line_y = y + 44 * scale
    middle = x + logo_w / 2
    draw.text((middle - auto_w / 2, line_y - 7 * scale), "A U T O", font=small_font, fill=GREY)
    gap = auto_w / 2 + 6 * scale
    draw.line((x, line_y, middle - gap, line_y), fill=GREY, width=1)
    draw.line((middle + gap, line_y, x + logo_w, line_y), fill=GREY, width=1)


# =====================================================================
# The browser window (the same in every split scene, so we draw it once)
# =====================================================================

WINDOW = (40, 26, WIDTH - 40, HEIGHT - 26)       # left, top, right, bottom
PHOTO_BOX = (600, 138, WIDTH - 70, HEIGHT - 52)  # where the photo goes


def draw_browser_window():
    frame = Image.new("RGBA", (WIDTH, HEIGHT), PAGE_BG + (255,))
    draw = ImageDraw.Draw(frame)
    left, top, right, bottom = WINDOW

    # Window body and tab bar.
    draw.rounded_rectangle(WINDOW, 12, fill=WINDOW_BG)
    draw.rounded_rectangle((left, top, right, top + 34), 12, fill=BAR_BG)
    draw.rectangle((left, top + 20, right, top + 34), fill=BAR_BG)

    # The three window dots (close / minimise / maximise).
    for i, colour in enumerate([(237, 95, 87), (245, 190, 79), (98, 197, 84)]):
        cx = left + 20 + i * 18
        draw.ellipse((cx - 5, top + 12, cx + 5, top + 22), fill=colour)

    # Tab title and address bar.
    draw.rounded_rectangle((left + 80, top + 6, left + 280, top + 34), 8, fill=WINDOW_BG)
    draw.text((left + 96, top + 11), "CWG Auto (Pty) Ltd", font=SMALL_FONT, fill=GREY)
    draw.rounded_rectangle((left + 300, top + 8, right - 220, top + 28), 10, fill=(30, 31, 34))
    draw.text((left + 316, top + 9), "https://cwgauto.co.za", font=SMALL_FONT, fill=GREY)

    # Website navigation bar: logo, menu, call button.
    draw_logo(draw, left + 50, top + 46)
    menu_x = right - 600
    for i, item in enumerate(MENU):
        colour = WHITE if i == 0 else GREY
        draw.text((menu_x, top + 60), item, font=SMALL_FONT, fill=colour)
        if i == 0:
            item_w = draw.textlength(item, font=SMALL_FONT)
            draw.line((menu_x, top + 82, menu_x + item_w, top + 82), fill=GOLD, width=2)
        menu_x += draw.textlength(item, font=SMALL_FONT) + 30
    draw.rounded_rectangle((right - 190, top + 52, right - 40, top + 84), 16, outline=GOLD, width=2)
    draw.text((right - 175, top + 58), "063 972 4186", font=LABEL_FONT, fill=GOLD)

    # Thin side rail on the left, like the concept video.
    draw.line((left + 30, top + 140, left + 30, bottom - 60), fill=(50, 52, 57), width=2)
    for i in range(3):
        draw.line((left + 22, top + 110 + i * 7, left + 38, top + 110 + i * 7), fill=GOLD, width=2)
    return frame


BROWSER = draw_browser_window()


# =====================================================================
# Drawing one frame of a scene
# =====================================================================

def draw_split_scene(scene, number, seconds_in):
    """A scene with text on the left and a photo on the right."""
    frame = BROWSER.copy()
    draw = ImageDraw.Draw(frame)
    progress = seconds_in / SCENE_SECONDS

    # Side rail: a gold marker that moves down as the scenes change.
    rail_top = WINDOW[1] + 140
    rail_step = (WINDOW[3] - 60 - rail_top) / len(SCENES)
    marker_top = rail_top + number * rail_step
    draw.line((WINDOW[0] + 30, marker_top, WINDOW[0] + 30, marker_top + rail_step), fill=GOLD, width=3)

    # Photo: slow zoom from 100% to 110%, with rounded corners.
    box_w = PHOTO_BOX[2] - PHOTO_BOX[0]
    box_h = PHOTO_BOX[3] - PHOTO_BOX[1]
    zoom = 1.0 + 0.10 * progress
    picture = ken_burns(scene["image"], box_w, box_h, scene["focus"], zoom)
    frame.paste(picture, PHOTO_BOX[:2], rounded_mask((box_w, box_h), 10))

    # Gold "scan" corner brackets on the photo.
    x1, y1, x2, y2 = PHOTO_BOX
    for (cx, cy, dx, dy) in [(x1 + 16, y1 + 16, 1, 1), (x2 - 16, y1 + 16, -1, 1),
                             (x1 + 16, y2 - 16, 1, -1), (x2 - 16, y2 - 16, -1, -1)]:
        draw.line((cx, cy, cx + 26 * dx, cy), fill=GOLD, width=2)
        draw.line((cx, cy, cx, cy + 26 * dy), fill=GOLD, width=2)

    # Text: each line appears a little after the one before it.
    text_x = 128
    y = 210

    def line_timing(order):
        """Opacity and slide offset for the `order`-th line of text."""
        start = 0.25 + order * 0.12
        amount = ease_out((seconds_in - start) / 0.6)
        return amount, int(24 * (1 - amount))

    opacity, rise = line_timing(0)
    draw_text_faded(frame, (text_x, y), scene["label"].upper(), LABEL_FONT, GOLD, opacity, rise)
    y += 36

    # Pick the biggest title size that still fits before the photo starts.
    title_font = fit_title_font(draw, scene["title"], PHOTO_BOX[0] - text_x - 40)
    for i, line in enumerate(scene["title"]):
        if scene.get("typewriter"):
            # Letters appear one by one, like someone typing.
            total_letters = sum(len(t) for t in scene["title"])
            letters_shown = int(total_letters * ease_out((seconds_in - 0.3) / 1.6))
            already = sum(len(t) for t in scene["title"][:i])
            visible = line[:max(0, letters_shown - already)]
            draw_text_faded(frame, (text_x, y), visible, title_font, WHITE, 1.0, 0)
        else:
            opacity, rise = line_timing(1 + i)
            draw_text_faded(frame, (text_x, y), line, title_font, WHITE, opacity, rise)
        y += 64
    y += 18

    order = 1 + len(scene["title"])
    for line in scene.get("body", []):
        opacity, rise = line_timing(order)
        draw_text_faded(frame, (text_x, y), line, BODY_FONT, GREY, opacity, rise)
        y += 28
        order += 1
    for item in scene.get("bullets", []):
        opacity, rise = line_timing(order)
        draw_text_faded(frame, (text_x, y), "•  " + item, BODY_FONT, WHITE, opacity, rise)
        y += 30
        order += 1

    # The gold outline button.
    opacity, rise = line_timing(order + 0.5)
    if opacity > 0:
        layer = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        layer_draw = ImageDraw.Draw(layer)
        alpha = int(255 * opacity)
        top = y + 24 + rise
        layer_draw.rounded_rectangle((text_x, top, text_x + 200, top + 40), 4, outline=GOLD + (alpha,), width=2)
        layer_draw.text((text_x + 20, top + 9), "cwgauto.co.za  →", font=LABEL_FONT, fill=GOLD + (alpha,))
        frame.alpha_composite(layer)

    return frame


def draw_final_scene(seconds_in):
    """Full-screen photo, logo and the company promise."""
    progress = seconds_in / FINAL_SECONDS
    picture = ken_burns(FINAL_SCENE["image"], WIDTH, HEIGHT, FINAL_SCENE["focus"], 1.12 - 0.12 * progress)
    frame = picture.convert("RGBA")

    # Darken the top and bottom so the white text stands out.
    shade = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    shade_draw = ImageDraw.Draw(shade)
    for row in range(HEIGHT):
        darkness = 60                                   # a little everywhere
        if row < 200:                                   # top: behind the logo
            darkness += int(120 * (1 - row / 200))
        if row > 330:                                   # bottom: behind the text
            darkness += int(185 * min(1, (row - 330) / 220))
        shade_draw.line((0, row, WIDTH, row), fill=(10, 10, 12, min(darkness, 240)))
    frame.alpha_composite(shade)

    draw = ImageDraw.Draw(frame)
    logo_opacity = ease_out((seconds_in - 0.2) / 0.8)
    if logo_opacity > 0:
        layer = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        draw_logo(ImageDraw.Draw(layer), WIDTH / 2 - 92, 70, scale=1.8)
        layer.putalpha(Image.eval(layer.getchannel("A"), lambda a: int(a * logo_opacity)))
        frame.alpha_composite(layer)

    for i, line in enumerate(["Minimise Downtime.", "Maximise Performance."]):
        opacity = ease_out((seconds_in - 0.6 - i * 0.3) / 0.7)
        line_w = draw.textlength(line, font=FINAL_FONT)
        draw_text_faded(frame, ((WIDTH - line_w) / 2, 470 + i * 62), line, FINAL_FONT, WHITE, opacity, int(20 * (1 - opacity)))

    contact = "cwgauto.co.za   |   063 972 4186   |   Beaufort West, N1"
    opacity = ease_out((seconds_in - 1.4) / 0.7)
    contact_w = draw.textlength(contact, font=BODY_FONT)
    draw_text_faded(frame, ((WIDTH - contact_w) / 2, 618), contact, BODY_FONT, GOLD, opacity, 0)
    return frame


# =====================================================================
# Putting the frames together
# =====================================================================

def build_timeline():
    """List of (start_second, length, draw_function) for every scene.
    Each scene starts FADE_SECONDS before the previous one ends, so they overlap."""
    timeline = []
    start = 0.0
    for number, scene in enumerate(SCENES):
        scene["image"] = load_photo(scene["photo"])
        timeline.append((start, SCENE_SECONDS,
                         lambda t, s=scene, n=number: draw_split_scene(s, n, t)))
        start += SCENE_SECONDS - FADE_SECONDS
    FINAL_SCENE["image"] = load_photo(FINAL_SCENE["photo"])
    timeline.append((start, FINAL_SECONDS, draw_final_scene))
    total_seconds = start + FINAL_SECONDS
    return timeline, total_seconds


def render_frame(timeline, now):
    """Draw the picture for time `now`, fading between scenes where they overlap."""
    frame = None
    for start, length, draw_scene in timeline:
        if start <= now < start + length:
            picture = draw_scene(now - start)
            if frame is None:
                frame = picture
            else:
                # The newer scene fades in over the older one.
                fade = (now - start) / FADE_SECONDS
                frame = Image.blend(frame, picture, min(1.0, fade))
    return frame.convert("RGB")


def main():
    timeline, total_seconds = build_timeline()
    frame_count = int(total_seconds * FPS)
    OUTPUT.parent.mkdir(exist_ok=True)

    # ffmpeg reads raw pictures from us and writes an MP4 that plays
    # everywhere (H.264, yuv420p, "faststart" so it starts quickly online).
    ffmpeg = subprocess.Popen(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", str(OUTPUT)],
        stdin=subprocess.PIPE,
    )
    for index in range(frame_count):
        now = index / FPS
        picture = render_frame(timeline, now)
        # Fade to black in the last half second.
        if now > total_seconds - 0.5:
            darkness = (now - (total_seconds - 0.5)) / 0.5
            picture = Image.blend(picture, Image.new("RGB", picture.size, (0, 0, 0)), darkness)
        ffmpeg.stdin.write(picture.tobytes())
        if index % FPS == 0:
            print(f"  {now:4.1f}s / {total_seconds:.1f}s")
    ffmpeg.stdin.close()
    ffmpeg.wait()
    print("Saved", OUTPUT.relative_to(PROJECT))


if __name__ == "__main__":
    main()
