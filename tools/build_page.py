"""
Build the CWG Auto homepage from wordpress/homepage.template.html.

It makes three things:
  1. wordpress/homepage.html  -> paste this into the WordPress Code editor.
     Photo placeholders become WordPress Media Library addresses.
  2. preview/index.html       -> open in a browser to check the page,
     using the photos straight from assets/images.
  3. site/                    -> the finished website, ready to put online
     (it is what Vercel serves). It holds index.html plus copies of only
     the photos, film, logo and CSS the page needs.

How to run:
    python tools/build_page.py

Why a template + build step instead of editing homepage.html directly?
The photo addresses are different on your computer and on WordPress.
Keeping one template means the text and layout only live in one place.
"""

import json
import re
import shutil
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TEMPLATE = PROJECT / "wordpress" / "homepage.template.html"
WORDPRESS_OUT = PROJECT / "wordpress" / "homepage.html"
PREVIEW_OUT = PROJECT / "preview" / "index.html"
SITE_FOLDER = PROJECT / "site"

# The website's main address. Search engines are told this is the one true
# address of the page (www.cwgauto.co.za redirects here, see vercel.json).
SITE_URL = "https://cwgauto.co.za/"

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


# The page "shell" around the content: head, header and footer.
# Words in capitals (CSS_PATH, LOGO_PATH...) are swapped for real values,
# because the preview and the live site keep their files in different places.
PAGE_SHELL = """<!DOCTYPE html>
<html lang="en-ZA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CWG Auto | Vehicle service, repairs &amp; 24/7 roadside assistance in Beaufort West</title>
<meta name="description" content="CWG Auto in Beaufort West on the N1: servicing, diagnostics, engine, brake and electrical repairs for cars, bakkies, buses and trucks, plus 24/7 roadside assistance. Call 063 972 4186.">
<meta name="theme-color" content="#0a0a0b">
<link rel="icon" type="image/png" href="FAVICON_PATH">
<!-- SEO: the one official address of this page, so Google doesn't treat
     cwgauto.co.za, www.cwgauto.co.za and cwgauto.vercel.app as copies. -->
<link rel="canonical" href="https://cwgauto.co.za/">
<!-- Link previews on WhatsApp, Facebook, LinkedIn ("Open Graph") and X. -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="CWG Auto">
<meta property="og:locale" content="en_ZA">
<meta property="og:url" content="https://cwgauto.co.za/">
<meta property="og:title" content="CWG Auto | Vehicle repairs &amp; 24/7 roadside assistance, Beaufort West">
<meta property="og:description" content="Servicing, diagnostics and repairs for cars, bakkies, buses and heavy trucks on the N1 in Beaufort West, plus 24/7 roadside assistance. Call 063 972 4186.">
<meta property="og:image" content="https://cwgauto.co.za/share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="CWG Auto logo over a heavy truck at the Beaufort West workshop">
<meta name="twitter:card" content="summary_large_image">
<!-- Business details in a format Google reads ("structured data"). It can
     show the address, phone number and services in search results. -->
<script type="application/ld+json">
BUSINESS_DATA
</script>
<!-- Start connecting to the font and style servers early: the page shows sooner. -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://unpkg.com">
<!-- WordPress's own block styles, so the preview matches the real site closely. -->
<link rel="stylesheet" href="https://unpkg.com/@wordpress/block-library@9/build-style/common.css">
<link rel="stylesheet" href="https://unpkg.com/@wordpress/block-library@9/build-style/style.css">
<!-- Our own look and movement: the same file you paste into WordPress. -->
<link rel="stylesheet" href="CSS_PATH">
<style>
  /* Things a WordPress theme would normally provide (header, footer,
     block layout). Needed for the preview and the stand-alone site. */
  body { margin: 0; background: #0a0a0b; }
  /* Header. Over the opening film it is see-through (like bugatti.com).
     As soon as you scroll it becomes a solid dark bar (class "is-solid",
     added by the small script at the bottom of the page), so it never
     blends into the text and photos of the sections below. */
  .preview-header { display: flex; justify-content: space-between; align-items: center;
    padding: 22px 6vw; color: #f2efe8; position: fixed; top: 0; left: 0; right: 0; z-index: 10;
    background-color: transparent;
    background-image: linear-gradient(rgba(10,10,11,.7), rgba(10,10,11,0));
    border-bottom: 1px solid transparent;
    transition: padding .4s ease, background-color .4s ease, border-color .4s ease, box-shadow .4s ease; }
  .preview-header.is-solid { padding-top: 14px; padding-bottom: 14px;
    background-image: none; background-color: rgba(10,10,11,.94);
    -webkit-backdrop-filter: blur(12px); backdrop-filter: blur(12px);
    border-bottom-color: rgba(201,169,110,.35); box-shadow: 0 10px 30px rgba(0,0,0,.45); }
  .preview-header nav a { color: #f2efe8; margin-left: 28px; text-decoration: none; font-size: 12px;
    letter-spacing: .2em; text-transform: uppercase; font-family: Inter, Arial, sans-serif;
    transition: color .3s ease; }
  .preview-header nav a:hover { color: #c9a96e; }
  /* The official logo, cream version (made by tools/make_logo_versions.py). */
  .preview-logo img { display: block; height: 38px; width: auto; transition: height .4s ease; }
  .preview-header.is-solid .preview-logo img { height: 32px; }
  /* Phone menu. The "menu" button (three lines) is hidden on computers.
     On phones the normal menu is replaced by a full-screen dark panel that
     slides down when the button is tapped (the script at the bottom of the
     page adds the class "menu-open" to the header). */
  .menu-toggle { display: none; }
  .nav-extra { display: none; }
  @media (max-width: 700px) {
    .menu-toggle { display: flex; flex-direction: column; justify-content: center; gap: 6px;
      width: 44px; height: 44px; padding: 10px; background: none; border: 1px solid rgba(242,239,232,.3);
      cursor: pointer; }
    .menu-toggle span { display: block; height: 1.5px; background: #f2efe8;
      transition: transform .35s ease, opacity .2s ease; }
    /* When open, the three lines turn into an X. */
    .menu-open .menu-toggle span:nth-child(1) { transform: translateY(7.5px) rotate(45deg); }
    .menu-open .menu-toggle span:nth-child(2) { opacity: 0; }
    .menu-open .menu-toggle span:nth-child(3) { transform: translateY(-7.5px) rotate(-45deg); }

    /* The panel itself: covers the screen, links stacked and large. */
    .preview-header nav { position: fixed; inset: 0; z-index: -1;
      display: flex; flex-direction: column; justify-content: center; padding: 96px 8vw 48px;
      background: #0a0a0b; visibility: hidden; opacity: 0; transform: translateY(-16px);
      transition: opacity .35s ease, transform .35s ease, visibility 0s linear .35s; }
    .menu-open nav { visibility: visible; opacity: 1; transform: none;
      transition: opacity .35s ease, transform .35s ease, visibility 0s; }
    .preview-header nav a { margin: 0; padding: 14px 0; border-bottom: 1px solid rgba(242,239,232,.1);
      font: italic 300 2rem/1.2 "Cormorant Garamond", Georgia, serif; letter-spacing: 0; text-transform: none; }
    /* Call and WhatsApp buttons at the bottom of the panel. */
    .nav-extra { display: flex; gap: 12px; margin-top: 36px; }
    .preview-header .nav-extra a { flex: 1; text-align: center; border: 1px solid #c9a96e; padding: 14px 10px;
      font: 500 11px/1 Inter, Arial, sans-serif; letter-spacing: .2em; text-transform: uppercase; }
    .preview-header .nav-extra a:first-child { background: #f2efe8; color: #0a0a0b; border-color: #f2efe8; }
    /* The blur effect would trap the full-screen panel inside the header bar,
       so phones get a plain solid colour instead. */
    .preview-header.is-solid { -webkit-backdrop-filter: none; backdrop-filter: none; background-color: rgba(10,10,11,.97); }
    .preview-header.menu-open { background-image: none; background-color: #0a0a0b; }
  }
  /* Menu links jump to a section: stop the section top hiding under the header. */
  html { scroll-padding-top: 72px; scroll-behavior: smooth; }
  @media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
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
  .site-footer { background: #0a0a0b; color: #a19d95; font: 13px/1.7 Inter, Arial, sans-serif;
    padding: 32px 6vw; display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px;
    border-top: 1px solid rgba(242,239,232,.14); }
  .site-footer a { color: #c9a96e; text-decoration: none; }
</style>
</head>
<body>
<header class="preview-header">
  <a class="preview-logo" href="#"><img src="LOGO_PATH" alt="CWG Auto"></a>
  <button class="menu-toggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="site-menu">
    <span></span><span></span><span></span>
  </button>
  <nav id="site-menu" aria-label="Main menu">
    <a href="#services">Services</a><a href="#fleet">Fleet</a><a href="#workshop">Workshop</a><a href="#team">Team</a><a href="#contact">Contact</a>
    <div class="nav-extra"><a href="tel:+27639724186">Call 24/7</a><a href="https://wa.me/27639724186">WhatsApp</a></div>
  </nav>
</header>
<main>
CONTENT
</main>
<footer class="site-footer">
  <span>&copy; 2026 CWG Auto (Pty) Ltd &middot; 8 Kinnear Street, Beaufort West</span>
  <span><a href="tel:+27639724186">063 972 4186</a> &middot; <a href="mailto:admin@cwgauto.co.za">admin@cwgauto.co.za</a></span>
</footer>
<script>
  // Make the header solid once the visitor scrolls away from the very top.
  // "toggle" adds the class when the test is true and removes it when false.
  const header = document.querySelector(".preview-header");
  function updateHeader() {
    header.classList.toggle("is-solid", window.scrollY > 40);
  }
  window.addEventListener("scroll", updateHeader, { passive: true });
  updateHeader();

  // Phone menu: the button opens and closes the full-screen panel.
  const menuButton = document.querySelector(".menu-toggle");
  function setMenu(open) {
    header.classList.toggle("menu-open", open);
    menuButton.setAttribute("aria-expanded", open ? "true" : "false");
    menuButton.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    // Stop the page behind the panel from scrolling while the menu is open.
    document.body.style.overflow = open ? "hidden" : "";
  }
  menuButton.addEventListener("click", function () {
    setMenu(!header.classList.contains("menu-open"));
  });
  // Tapping a link closes the menu, then the page jumps to that section.
  document.querySelectorAll("#site-menu a").forEach(function (link) {
    link.addEventListener("click", function () { setMenu(false); });
  });
  // The Escape key closes it too (for keyboard users).
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") { setMenu(false); }
  });
</script>
</body>
</html>
"""


# Facts here must match the company profile and letterhead. Opening hours
# are left out on purpose: we only know roadside help is 24/7, not the
# workshop's hours. Add "openingHours" once the owner confirms them.
SERVICES = [
    "Engine repairs and overhauls",
    "Routine servicing (minor and major)",
    "Brake, clutch and suspension repairs",
    "Electrical fault-finding and repairs",
    "Advanced diagnostic testing",
    "Truck and bus repairs",
    "Fleet maintenance contracts",
    "24/7 emergency roadside and breakdown assistance",
]
BUSINESS = {
    "@context": "https://schema.org",
    "@type": "AutoRepair",
    "@id": SITE_URL + "#business",
    "name": "CWG Auto",
    "legalName": "CWG Auto (Pty) Ltd",
    "url": SITE_URL,
    "logo": SITE_URL + "logo/cwg-auto-logo-dark.png",
    "image": SITE_URL + "share.jpg",
    "description": "Vehicle servicing, diagnostics and repairs for cars, bakkies, buses and heavy "
                   "trucks in Beaufort West on the N1, with 24/7 emergency roadside assistance.",
    "telephone": "+27639724186",
    "email": "admin@cwgauto.co.za",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "8 Kinnear Street",
        "addressLocality": "Beaufort West",
        "addressRegion": "Western Cape",
        "addressCountry": "ZA",
    },
    "areaServed": ["Beaufort West", "Central Karoo", "N1 highway"],
    # The official Google Business Profile: tells Google the website and the
    # profile (with its reviews) belong to the same business.
    "sameAs": ["https://share.google/rsv92hN9daBzsI83a"],
    "hasOfferCatalog": {
        "@type": "OfferCatalog",
        "name": "Services",
        "itemListElement": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": name}}
            for name in SERVICES
        ],
    },
}


def add_lazy_loading(html):
    """Tell the browser to load photos only when they are about to scroll
    into view. The first screen (the film) then appears much faster, which
    Google also rewards. Every photo in the page content is below the film."""
    return html.replace("<img ", '<img loading="lazy" decoding="async" ')


def build_page(html, image_folder, video_folder, css_path, logo_folder):
    """Make a complete web page (shell + content) with the given file paths."""
    html = IMAGE_PLACEHOLDER.sub(lambda match: image_folder + match.group(1), html)
    html = VIDEO_PLACEHOLDER.sub(lambda match: video_folder + match.group(1), html)
    # Show the film's first frame while the film itself is still loading.
    html = html.replace('<video class="wp-block-cover__video-background',
                        f'<video poster="{video_folder}cwg-hero-poster.jpg" class="wp-block-cover__video-background')
    html = add_preview_layout_classes(html)
    html = add_lazy_loading(html)
    page = PAGE_SHELL.replace("CONTENT", html)
    page = page.replace("BUSINESS_DATA", json.dumps(BUSINESS, indent=2, ensure_ascii=False))
    page = page.replace("CSS_PATH", css_path)
    page = page.replace("LOGO_PATH", logo_folder + "cwg-auto-logo-cream.png")
    page = page.replace("FAVICON_PATH", logo_folder + "cwg-auto-logo-dark.png")
    return page


def build_preview_version(html):
    """Preview: points straight at the files in the project folders."""
    return build_page(html, "../assets/images/", "../video/", "../wordpress/site.css", "../assets/logo/")


def build_site_folder(html):
    """The live website: one folder with index.html and copies of only the
    files it uses. We empty the folder first so old files don't linger."""
    if SITE_FOLDER.exists():
        shutil.rmtree(SITE_FOLDER)
    for sub_folder in ("images", "video", "logo"):
        (SITE_FOLDER / sub_folder).mkdir(parents=True)

    for name in sorted(set(IMAGE_PLACEHOLDER.findall(html))):
        shutil.copy(PROJECT / "assets" / "images" / name, SITE_FOLDER / "images" / name)
    for name in sorted(set(VIDEO_PLACEHOLDER.findall(html))) + ["cwg-hero-poster.jpg"]:
        shutil.copy(PROJECT / "video" / name, SITE_FOLDER / "video" / name)
    for name in ("cwg-auto-logo-cream.png", "cwg-auto-logo-dark.png"):
        shutil.copy(PROJECT / "assets" / "logo" / name, SITE_FOLDER / "logo" / name)
    shutil.copy(PROJECT / "wordpress" / "site.css", SITE_FOLDER / "site.css")
    shutil.copy(PROJECT / "assets" / "share" / "cwg-auto-share.jpg", SITE_FOLDER / "share.jpg")

    # robots.txt: search engines may read everything, and here is the sitemap.
    (SITE_FOLDER / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\nSitemap: " + SITE_URL + "sitemap.xml\n", encoding="utf-8")
    # sitemap.xml: the list of pages on the site (just the one, for now).
    (SITE_FOLDER / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{SITE_URL}</loc></url>\n"
        "</urlset>\n", encoding="utf-8")

    page = build_page(html, "images/", "video/", "site.css", "logo/")
    (SITE_FOLDER / "index.html").write_text(page, encoding="utf-8")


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

    build_site_folder(clean)
    print("Wrote", SITE_FOLDER.relative_to(PROJECT), "(the website for Vercel)")


if __name__ == "__main__":
    main()
