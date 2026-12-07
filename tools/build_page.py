"""
Build the CWG Auto homepage from wordpress/homepage.template.html.

It makes two files:
  1. wordpress/homepage.html  -> paste this into the WordPress Code editor.
     Photo placeholders become WordPress Media Library addresses.
  2. preview/index.html       -> open in a browser to see roughly how the
     page will look, using the local photos in assets/images.

How to run:
    python tools/build_page.py

Why a template + build step instead of editing homepage.html directly?
The photo addresses are different on your computer and on WordPress.
Keeping one template means the text and layout only live in one place.
"""

import json
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TEMPLATE = PROJECT / "wordpress" / "homepage.template.html"
WORDPRESS_OUT = PROJECT / "wordpress" / "homepage.html"
PREVIEW_OUT = PROJECT / "preview" / "index.html"

# Where WordPress.com keeps uploaded photos. Photos uploaded in
# December 2026 land in .../uploads/2026/12/. If you upload them in
# another month, check one photo's address in the Media Library and
# change this line to match.
MEDIA_BASE_URL = "https://asandagwala-ydewp.wordpress.com/wp-content/uploads/2026/12/"

# Matches placeholders such as {{img:cwg-team.jpg}} and remembers the file name.
IMAGE_PLACEHOLDER = re.compile(r"\{\{img:([^}]+)\}\}")

# Same idea for films, e.g. {{video:cwg-hero-loop.mp4}}. Films live in the
# video/ folder on your computer, but in the same Media Library on WordPress.
VIDEO_PLACEHOLDER = re.compile(r"\{\{video:([^}]+)\}\}")


def remove_template_notes(html):
    """Drop the big explanation comment at the top of the template.
    It's for people reading the file, not for WordPress."""
    # The note itself mentions "<!-- wp:heading -->", so we can't simply
    # cut at the first "-->". Instead we start at the first section label.
    first_section = html.index("<!-- ====")
    return html[first_section:].strip() + "\n"


def remove_section_labels(html):
    """Drop our '<!-- ==== 1. HERO ==== -->' labels.
    They are helpful in the template but WordPress doesn't need them."""
    return re.sub(r"<!-- =+ .*? =+ -->\n", "", html)


def build_wordpress_version(html):
    html = IMAGE_PLACEHOLDER.sub(lambda match: MEDIA_BASE_URL + match.group(1), html)
    html = VIDEO_PLACEHOLDER.sub(lambda match: MEDIA_BASE_URL + match.group(1), html)
    return html


def add_preview_layout_classes(html):
    """In real WordPress, the server adds layout classes (grid, centred
    content width) when it shows the page. A plain HTML file doesn't get
    that, so we add simple versions here - for the preview only."""

    # Find each block comment with its settings, and the HTML tag after it.
    block_then_tag = re.compile(r'<!-- wp:(group|cover) (\{.*?\}) -->\n<div ([^>]*?)class="([^"]*)"')

    def add_classes(match):
        block_name, settings_text, before_class, classes = match.groups()
        settings = json.loads(settings_text)
        layout = settings.get("layout", {})
        extra_style = ""
        if layout.get("type") == "grid":
            classes += " preview-grid"
            if "columnCount" in layout:
                # A fixed number of columns, e.g. a 2 x 2 photo grid.
                extra_style = f"--cols:repeat({layout['columnCount']}, 1fr);"
            else:
                # As many columns as fit, each at least this wide.
                min_width = layout.get("minimumColumnWidth", "250px")
                extra_style = f"--cols:repeat(auto-fill, minmax(min({min_width}, 100%), 1fr));"
        elif layout.get("type") == "constrained":
            classes += " preview-constrained"
            extra_style = f"--content-size:{layout.get('contentSize', '1140px')};"
            if layout.get("justifyContent") == "left":
                classes += " preview-left"
        elif layout.get("type") == "flex":
            # A row of items side by side (e.g. the workshop photo strip).
            classes += " preview-flex"
            if layout.get("flexWrap") == "nowrap":
                extra_style = "--wrap:nowrap;"
        gap = settings.get("style", {}).get("spacing", {}).get("blockGap")
        if gap:
            extra_style += f"--gap:{gap};"
        tag = f'<!-- wp:{block_name} {settings_text} -->\n<div {before_class}class="{classes}"'
        if extra_style:
            tag += f' data-preview-style="{extra_style}"'
        return tag

    html = block_then_tag.sub(add_classes, html)
    # Merge our extra CSS variables into the element's style attribute.
    html = re.sub(r'data-preview-style="([^"]*)" style="', r'style="\1', html)
    html = re.sub(r'data-preview-style="([^"]*)"', r'style="\1"', html)
    return html


PREVIEW_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CWG Auto - homepage preview</title>
<!-- WordPress's own block styles, so the preview matches the real site closely. -->
<link rel="stylesheet" href="https://unpkg.com/@wordpress/block-library@9/build-style/common.css">
<link rel="stylesheet" href="https://unpkg.com/@wordpress/block-library@9/build-style/style.css">
<!-- Our own look and movement: the same file you paste into WordPress. -->
<link rel="stylesheet" href="../wordpress/site.css">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Michroma&display=swap">
<style>
  /* Stand-ins for things the WordPress theme normally provides. Preview only. */
  body { margin: 0; background: #0a0a0b; }
  /* See-through header floating over the hero film, like bugatti.com.
     On WordPress this is the theme's header (see wordpress/header.html). */
  .preview-header { display: flex; justify-content: space-between; align-items: center;
    padding: 22px 6vw; color: #f2efe8; position: fixed; top: 0; left: 0; right: 0; z-index: 10;
    background: linear-gradient(rgba(10,10,11,.7), rgba(10,10,11,0)); }
  .preview-header nav a { color: #f2efe8; margin-left: 28px; text-decoration: none; font-size: 12px;
    letter-spacing: .2em; text-transform: uppercase; font-family: Inter, Arial, sans-serif; }
  /* Stand-in for the official logo (wide "CWG" with "AUTO" between two
     lines). Michroma is a free Google font close to the logo's lettering.
     On WordPress, upload the real logo file instead. */
  .preview-logo { font-family: Michroma, "Arial Black", sans-serif; font-size: 24px; letter-spacing: 3px; line-height: 1; color: #f2efe8; }
  .preview-logo small { display: flex; align-items: center; gap: 8px; font-family: Inter, Arial, sans-serif;
    font-size: 8px; letter-spacing: 5px; color: #f2efe8; margin-top: 6px; }
  .preview-logo small::before, .preview-logo small::after { content: ""; flex: 1; height: 1px; background: #f2efe8; opacity: .7; }
  @media (max-width: 700px) { .preview-header nav { display: none; } }
  /* A cover's dark overlay and photo must stay full width. */
  .preview-constrained > :not(.wp-block-cover__background):not(.wp-block-cover__image-background):not(.wp-block-cover__video-background) { max-width: var(--content-size); margin-left: auto !important; margin-right: auto !important; }
  .preview-constrained > .wp-block-cover__inner-container,
  .wp-block-cover.preview-constrained .wp-block-cover__inner-container > * { max-width: var(--content-size); margin-left: auto; margin-right: auto; }
  .wp-block-cover.preview-constrained .wp-block-cover__inner-container { width: 100%; }
  /* "justifyContent: left" in WordPress = keep the narrow column on the left. */
  .preview-left.preview-constrained > *,
  .wp-block-cover.preview-left .wp-block-cover__inner-container > * { margin-left: 0 !important; }
  .preview-grid { display: grid; gap: var(--gap, 24px);
    grid-template-columns: var(--cols); }
  .preview-flex { display: flex; flex-wrap: var(--wrap, wrap); gap: var(--gap, 24px); }
  .wp-block-group > * + *, .wp-block-column > * + * { margin-top: 1.1rem; }
  .preview-grid > * + *, .preview-flex > * + * { margin-top: 0; }
  .wp-block-image { margin: 0; }
  .wp-block-image img { width: 100%; display: block; }
  .wp-block-buttons { display: flex; gap: 12px; flex-wrap: wrap; }
  .wp-block-cover .wp-block-buttons { justify-content: center; } /* WordPress adds this itself */
  .wp-element-button { padding: 14px 26px; text-decoration: none; display: inline-block; }
  .wp-block-columns { gap: 56px; }
  h1, h2, h3 { margin: 0; }
</style>
</head>
<body>
<header class="preview-header">
  <div class="preview-logo">CWG<small>AUTO</small></div>
  <nav><a href="#services">Services</a><a href="#fleet">Fleet</a><a href="#workshop">Workshop</a><a href="#team">Team</a><a href="#contact">Contact</a></nav>
</header>
<main>
CONTENT
</main>
</body>
</html>
"""


def build_preview_version(html):
    html = IMAGE_PLACEHOLDER.sub(lambda match: "../assets/images/" + match.group(1), html)
    html = VIDEO_PLACEHOLDER.sub(lambda match: "../video/" + match.group(1), html)
    html = add_preview_layout_classes(html)
    return PREVIEW_PAGE.replace("CONTENT", html)


def main():
    template = TEMPLATE.read_text(encoding="utf-8")
    clean = remove_section_labels(remove_template_notes(template))

    WORDPRESS_OUT.write_text(build_wordpress_version(clean), encoding="utf-8")

    PREVIEW_OUT.parent.mkdir(exist_ok=True)
    PREVIEW_OUT.write_text(build_preview_version(clean), encoding="utf-8")

    # Every photo should appear only once on the page. We count photos
    # shown with <img src="..."> and background photos (url(...)).
    # A cover block also names its photo in its settings comment; that is
    # the same use, so we don't count it.
    photo_uses = re.findall(r'(?:src="|url\()\{\{img:([^}]+)\}\}', clean)
    for name in sorted(set(photo_uses)):
        if photo_uses.count(name) > 1:
            print("WARNING: photo used more than once:", name)
    print(len(photo_uses), "photos used on the page")

    # Warn about any photo the page uses that isn't in assets/images.
    for name in sorted(set(IMAGE_PLACEHOLDER.findall(clean))):
        if not (PROJECT / "assets" / "images" / name).exists():
            print("WARNING: missing photo:", name)
    for name in sorted(set(VIDEO_PLACEHOLDER.findall(clean))):
        if not (PROJECT / "video" / name).exists():
            print("WARNING: missing video:", name)

    print("Wrote", WORDPRESS_OUT.relative_to(PROJECT))
    print("Wrote", PREVIEW_OUT.relative_to(PROJECT))


if __name__ == "__main__":
    main()
