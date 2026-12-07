"""
Make the silent, looping "film" that plays behind the first screen of the
website (the way bugatti.com opens with a full-screen film).

It uses three REAL truck photos. Each one is shown with a slow camera
move (zoom + drift), colour-graded dark and warm so white text reads well
on top, and fades into the next. The last shot fades back into the first,
so the loop has no visible jump.

How to run it (needs: pip install pillow imageio-ffmpeg):
    python tools/make_hero_video.py
Results:
    video/cwg-hero-loop.mp4   the film (no sound, so browsers allow autoplay)
    video/cwg-hero-poster.jpg the first frame, shown while the film loads
"""

import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

# ken_burns() cuts a zoomed piece out of a photo. We reuse the one from
# the promo video script so the two videos move the same way.
from make_promo_video import ken_burns

PROJECT = Path(__file__).resolve().parent.parent
PHOTOS = PROJECT / "assets" / "images"
VIDEO_OUT = PROJECT / "video" / "cwg-hero-loop.mp4"
POSTER_OUT = PROJECT / "video" / "cwg-hero-poster.jpg"

WIDTH, HEIGHT = 1920, 1080
FPS = 24
SHOT_SECONDS = 7.0      # how long each photo is on screen
FADE_SECONDS = 1.4      # how long one photo takes to fade into the next

# Each shot: photo, where the camera starts and ends (focus points,
# 0..1 across and down), and how far it zooms.
SHOTS = [
    {"photo": "truck-61-at-workshop.jpg", "from": (0.50, 0.55), "to": (0.58, 0.50), "zoom": (1.05, 1.18)},
    {"photo": "truck-63-abnormal-load.jpg", "from": (0.35, 0.55), "to": (0.50, 0.55), "zoom": (1.15, 1.05)},
    {"photo": "truck-61-roadside-repair.jpg", "from": (0.60, 0.48), "to": (0.55, 0.42), "zoom": (1.05, 1.16)},
]


def smooth(progress):
    """Ease in and out, so the camera starts and stops gently."""
    return progress * progress * (3 - 2 * progress)


def make_vignette():
    """A soft dark frame around the edges, like a film camera lens."""
    small = Image.new("L", (192, 108), 0)
    ImageDraw.Draw(small).ellipse((-30, -25, 222, 133), fill=255)
    small = small.filter(ImageFilter.GaussianBlur(18))
    mask = small.resize((WIDTH, HEIGHT), Image.BICUBIC)
    black = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    return black, mask


VIGNETTE_BLACK, VIGNETTE_MASK = make_vignette()
WARM_TINT = Image.new("RGB", (WIDTH, HEIGHT), (60, 42, 18))   # champagne-gold cast


def colour_grade(picture):
    """Darker, less colourful, a little warm, with a vignette.
    Why: the white headline on top must be easy to read, and a muted,
    warm look feels premium (like the Gemini concept video)."""
    picture = ImageEnhance.Color(picture).enhance(0.55)
    picture = ImageEnhance.Brightness(picture).enhance(0.55)
    picture = ImageEnhance.Contrast(picture).enhance(1.1)
    picture = Image.blend(picture, WARM_TINT, 0.18)
    # Keep the middle as it is, darken towards the edges.
    return Image.composite(picture, VIGNETTE_BLACK, VIGNETTE_MASK)


def draw_shot(shot, seconds_in):
    progress = smooth(min(1.0, seconds_in / SHOT_SECONDS))
    focus_x = shot["from"][0] + (shot["to"][0] - shot["from"][0]) * progress
    focus_y = shot["from"][1] + (shot["to"][1] - shot["from"][1]) * progress
    zoom = shot["zoom"][0] + (shot["zoom"][1] - shot["zoom"][0]) * progress
    return ken_burns(shot["image"], WIDTH, HEIGHT, (focus_x, focus_y), zoom)


def main():
    for shot in SHOTS:
        shot["image"] = Image.open(PHOTOS / shot["photo"]).convert("RGB")

    # Shots overlap by FADE_SECONDS, and the film is a circle: after the
    # last shot comes the first one again.
    step = SHOT_SECONDS - FADE_SECONDS
    total_seconds = step * len(SHOTS)
    frame_count = int(total_seconds * FPS)

    VIDEO_OUT.parent.mkdir(exist_ok=True)
    ffmpeg = subprocess.Popen(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p",
         "-an", "-movflags", "+faststart", str(VIDEO_OUT)],
        stdin=subprocess.PIPE,
    )

    for index in range(frame_count):
        now = index / FPS
        # Which shots are on screen now? "seconds_in" = how long each has been showing.
        showing = []
        for number, shot in enumerate(SHOTS):
            seconds_in = (now - number * step) % total_seconds
            if seconds_in < SHOT_SECONDS:
                showing.append((seconds_in, shot))
        # Oldest first, so the newest shot fades in on top.
        showing.sort(key=lambda item: -item[0])
        picture = draw_shot(showing[0][1], showing[0][0])
        if len(showing) > 1:
            newer_seconds, newer_shot = showing[1]
            fade = smooth(min(1.0, newer_seconds / FADE_SECONDS))
            picture = Image.blend(picture, draw_shot(newer_shot, newer_seconds), fade)

        picture = colour_grade(picture)
        if index == 0:
            picture.save(POSTER_OUT, quality=82)
        ffmpeg.stdin.write(picture.tobytes())
        if index % (FPS * 2) == 0:
            print(f"  {now:4.1f}s / {total_seconds:.1f}s")

    ffmpeg.stdin.close()
    ffmpeg.wait()
    print("Saved", VIDEO_OUT.relative_to(PROJECT), "and", POSTER_OUT.relative_to(PROJECT))


if __name__ == "__main__":
    main()
