# CWG Auto website – handover

Anyone (person or AI agent) should be able to continue from this file alone.

## What has been done (newest first)

### 2026-12-07 (late night): Google reviews link
- The reviews section has a **"Read all reviews on Google"** button. It opens
  in a new tab and goes to a Google Maps search for "CWG Auto 8 Kinnear
  Street Beaufort West", which shows the business profile and its reviews.
- A web search couldn't find the exact profile link. When the owner sends it
  (Google Maps → the CWG Auto profile → *Share* → *Copy link*), replace the
  `href` of that button in `wordpress/homepage.template.html`. Also add it as
  `"sameAs": ["<link>"]` to `BUSINESS` in `tools/build_page.py` so Google
  connects the website to the profile.

### 2026-12-07 (late night): phone menu
- On phones (screens up to 700px wide) the header shows a menu button (three
  lines). Tapping it opens a full-screen dark panel with the five section links
  in large italic type, plus **Call 24/7** and **WhatsApp** buttons. The button
  turns into an X to close it. Tapping a link, or pressing Escape, also closes it.
  The page behind doesn't scroll while the menu is open.
- It replaces the lone "Call 24/7" button added earlier. The code (HTML, CSS and
  a short script) lives in `PAGE_SHELL` in `tools/build_page.py`.

### 2026-12-07 (late night): header fix + automatic deploys
- The header used to be a see-through shadow the whole way down, so it
  blended into the photos and text below. Now it is see-through only over the
  opening film. **Once you scroll it becomes a solid dark bar** with a thin gold
  line (a small script adds the class `is-solid`).
- **GitHub → Vercel auto-deploy works:** pushing to `main` on
  github.com/asandagwala/cwgauto publishes the site to cwgauto.co.za in about
  20 seconds (tested 2026-12-07).

### 2026-12-07 (late night): SEO (being found on Google)
- **One main address:** `www.cwgauto.co.za` and `cwgauto.vercel.app` now
  permanently redirect (308) to **https://cwgauto.co.za/** (rules in
  `vercel.json`). The page also names it as its "canonical" address.
- **Business details for Google** ("structured data", type `AutoRepair`):
  name, address, phone, email, logo and all 8 services. It's built from the
  `BUSINESS` dictionary in `tools/build_page.py`. Opening hours are left
  out until the owner confirms them.
- **Link previews** (WhatsApp, Facebook, LinkedIn, X): a 1200 x 630 picture
  made by `tools/make_share_image.py` → `assets/share/cwg-auto-share.jpg`,
  served as `/share.jpg`.
- `robots.txt` and `sitemap.xml` are written into `site/` by the build.
- The heading "Minimise downtime." carries hidden extra words for Google
  and screen readers ("…vehicle service, repairs and 24/7 roadside
  assistance in Beaufort West"), using the `screen-reader-text` class. It
  looks the same on screen.
- Photos load only when they scroll near (`loading="lazy"`), so the first
  screen appears faster. Page language is set to South African English (`en-ZA`).

### 2026-12-07 (night): LIVE on Vercel instead of WordPress
- The WordPress.com site is on the **free plan**, which can't upload video or
  add custom CSS. So the owner chose to host the site on **Vercel** instead.
  There, everything (film, fonts, movement) works for free.
- **Live addresses: https://cwgauto.co.za and https://www.cwgauto.co.za**
  (also https://cwgauto.vercel.app) (Vercel project `cwgauto`,
  account `asandagwala-2792`, team `asanda-dunn`).
- `python tools/build_page.py` now also builds `site/`, the finished website:
  `index.html` plus copies of only the files it uses. It adds a footer, a page
  title and description for Google, a favicon, and the film's poster frame.
- `vercel.json` tells Vercel to serve `site/` with no build step.
  `.vercelignore` makes sure only `site/` is uploaded.
- Finance email changed to `charltongouws@gmail.com` at the owner's request.
  The admin email stays `admin@cwgauto.co.za`.

### 2026-12-07 (night): official logo file added
- The owner sent `cwg_auto_logo.svg`. It is saved unchanged as
  `assets/logo/cwg-auto-logo-original.svg`.
- Note: the SVG is really a PNG picture (752 x 288) wrapped in SVG, not
  true vector lines. It is fine for the website, but for print or large signs
  ask the designer for the real vector file.
- `tools/make_logo_versions.py` makes trimmed versions with see-through backgrounds:
  - `assets/logo/cwg-auto-logo-dark.png`: dark logo, for light backgrounds.
  - `assets/logo/cwg-auto-logo-cream.png`: cream logo (`#f2efe8`), for the
    dark site header. The preview header now uses this one.

### 2026-12-07 (evening): design 5 "Cinematic workshop" (current)
- The owner loves the opening film from design 4 (screen recording) and also
  loves the homepage of westcoasttire.com, but said design 4 had **too little
  text about the services**. Design 5 combines both:
  - **Opening kept from design 4:** full-screen film of real CWG trucks,
    "Minimise downtime." in a thin italic serif, "Maximise performance." in gold.
  - **Below it, West Coast Tire's structure:** a lighter intro box, "What makes
    CWG Auto different?" with three gold line icons, **all 8 services from the
    company profile as photo tiles with a round arrow button and a paragraph
    each**, a workshop section with a gold offset frame and the facilities list,
    "who we work for" cards, numbers, team, review cards and contact.
  - Inspired by West Coast Tire's layout, not copied: our own text, photos and colours.
  - Every photo is still used **once**: 3 in the film and 11 on the page.
- Official logo seen for the first time: a wide, bold "CWG" with "AUTO"
  between two thin lines underneath. The file arrived later (see above).
- Design 4 (cinematic, every section a full-screen photo) is in commit `fc2f808`.

### 2026-12-07 (afternoon): videos, no more orange
- The owner said orange is "old school", so it was replaced everywhere by
  **champagne gold `#c9a96e`** on black/charcoal with cream text.
- `tools/make_promo_video.py` makes `video/cwg-promo.mp4`, a 16-second promo
  (a website mock-up in the style of a concept video the owner liked) using the
  real CWG photos and team.
- `tools/make_hero_video.py` makes `video/cwg-hero-loop.mp4` (2.4 MB, 16.8 s,
  silent, seamless loop) plus `video/cwg-hero-poster.jpg`. It uses three truck
  photos with slow camera moves, a dark warm colour grade and crossfades.
- Design 3 (a "truck dashboard" idea) was tried and dropped. It was never committed.

### 2026-12-07 (earlier)
- Design 1 (dark/orange) and design 2 (light, with movement) were rejected
  ("horrible", "not creative"). They are in git history (`17928a8`, `aa6442a`).
- Photos resized, with GPS data stripped (`tools/prepare_images.py`). Near-copies
  were removed, leaving 14 photos.
- Contact details come from the **official letterhead**. It is newer than the
  company profile, so it wins where they differ:
  - Emails: `admin@cwgauto.co.za` (admin), `charltongouws@gmail.com` (finance).
    The owner replaced the letterhead's `charlton@cwgauto.co.za` with the Gmail
    address on 2026-12-07.
    The profile says `.com`, which is out of date.
  - Address: **8 Kinnear Street**, Beaufort West (the profile says "Kinear").
  - Phones: 063 972 4186 (main, used on all Call buttons), 071 747 2814.

## How the project works (plain language)

WordPress saves every page as HTML with special comments such as
`<!-- wp:heading -->`. Those comments mark each "block" (heading, image,
button…), so the page stays editable with clicks in the WordPress editor.

```
wordpress/homepage.template.html   <- EDIT THIS: text, layout
        |
        |  python tools/build_page.py
        v
wordpress/homepage.html            <- paste into WordPress (media point at the Media Library)
preview/index.html                 <- look at it locally (media point at assets/ and video/)

wordpress/site.css                 <- fonts, gold details, icons, movement; paste into "Additional CSS"
```

- Placeholders: `{{img:file.jpg}}` is a photo from `assets/images/`, and
  `{{video:file.mp4}}` is a film from `video/`.
- The build warns if a photo is used twice or a file is missing.
- Sections, top to bottom (CSS class, link anchor):
  1. film hero (`cwg-hero`)
  2. intro box (`cwg-band`)
  3. why CWG (`cwg-why`, `#about`)
  4. services (`cwg-services`, `#services`)
  5. workshop (`cwg-workshop`, `#workshop`)
  6. who we work for (`cwg-clients`, `#fleet`)
  7. numbers (`cwg-figures`)
  8. team (`cwg-team`, `#team`)
  9. reviews (`cwg-reviews`, `#reviews`)
  10. contact (`cwg-contact`, `#contact`)

  For menu links use e.g. `/#services`.
- Do not put ordinary HTML comments (`<!-- note -->`) between blocks in the
  template, because WordPress would show them as a stray "Classic" block. Only
  the `<!-- ==== label ==== -->` lines are safe, because the build removes them.
- Fonts: Cormorant Garamond (italic headings) and Inter (text), loaded by `site.css`.
- Movement: the film and headline fade in on load. Sections rise in as you
  scroll (Chrome, Edge, Safari 26+). Service photos zoom and their arrow turns
  gold on hover. All of it is switched off for "reduced motion" users.

### Preview locally
```
python -m http.server 8790
```
Then open http://localhost:8790/preview/index.html. (`.claude/launch.json` does
the same for the Claude app's browser.) The see-through header in the preview
is a stand-in that uses the real cream logo. On WordPress, the theme's
header has to be styled the same way.

### Re-make the videos
```
pip install pillow imageio-ffmpeg
python tools/make_hero_video.py
python tools/make_promo_video.py
```
Run these from the project folder. Don't add Python's `-I` flag, because it
stops the hero script from finding `make_promo_video.py`.

## Deploying (Vercel, current)

1. Change the template or CSS, then run `python tools/build_page.py`.
   **Always run the build before committing:** Vercel does not build anything.
   It serves the `site/` folder exactly as it is in git.
2. Check http://localhost:8790/site/index.html (server: `python -m http.server 8790`).
3. Commit (including `site/`) and `git push origin main`. Vercel publishes
   automatically in about 20 seconds.
   (Manual alternative: `npx vercel deploy --prod --yes`, signed in with
   `npx vercel login`.)

**Domain status (2026-12-07): DONE.** Both addresses are verified in Vercel
and serve the site over HTTPS. The Cloudflare records in place are:

| Type  | Name  | Target                                | Proxy status        |
|-------|-------|---------------------------------------|---------------------|
| CNAME | `@`   | `38ba0a00c5b0e93a.vercel-dns-017.com` | DNS only (grey cloud) |
| CNAME | `www` | `38ba0a00c5b0e93a.vercel-dns-017.com` | DNS only (grey cloud) |

To check them, run `npx vercel domains verify cwgauto.co.za` (and the same for `www.`).
Email is on **Zoho** (MX `mx.zoho.com`, `mx2.zoho.com`, `mx3.zoho.com`). Leave those
records and any TXT records alone. Ignore Vercel's suggestion to switch
nameservers to `ns1/ns2.vercel-dns.com`, because that would move all DNS away
from Cloudflare.

**Custom domain, general steps (DNS is on Cloudflare):** add the domain in Vercel (Project →
Settings → Domains, or `npx vercel domains add <domain>`). Then, in Cloudflare
DNS, add the records Vercel shows. Usually that's an `A` record for the bare
domain pointing to Vercel's IP, and a `CNAME` for `www` pointing to Vercel.
Set them to **DNS only (grey cloud)** so Vercel can issue the HTTPS
certificate. **Do not touch the MX/TXT email records**, or email to
`admin@cwgauto.co.za` will stop working.

**Undo a bad deploy:** Vercel dashboard → Deployments → pick the previous one →
*Promote to Production* (or `npx vercel rollback`).

## Deploying to WordPress.com (old route, kept for reference)

Site: https://asandagwala-ydewp.wordpress.com (admin: `/wp-admin/`).

1. **Upload media:** WP Admin → Media → Add New. Drag in all 14 files from
   `assets/images/`, plus `video/cwg-hero-loop.mp4` and `video/cwg-hero-poster.jpg`.
   **Uploading video needs a paid WordPress.com plan.** Without one, the hero
   can use the poster image instead. Change `{{video:…}}` to a photo cover.
2. **Check one file's address** in the Media Library. It should look like
   `.../wp-content/uploads/2026/12/cwg-team-smiling.jpg`. If the year or month
   differs, change `MEDIA_BASE_URL` in `tools/build_page.py` and run
   `python tools/build_page.py`.
3. **Open the homepage in the editor** → ⋮ (top right) → *Code editor* →
   select all → paste the whole of `wordpress/homepage.html` → *Exit code
   editor* → *Save*.
4. If any block says "This block contains unexpected or invalid content",
   click *Attempt block recovery*.
5. **Styles:** Appearance → Editor → Styles → ⋮ → *Additional CSS* → paste
   all of `wordpress/site.css` → Save. **This needs a plan that includes custom
   CSS.** Without it, the page still works (colours are set on the blocks), but
   the fonts, icons, arrows, frames and movement are missing.
6. **Page template:** give the homepage a template with no page title and no
   gaps, so the film starts at the very top. Make the header see-through over
   the film, with a cream logo and menu.
7. **Logo:** Site Editor → Header → Site Logo → upload
   `assets/logo/cwg-auto-logo-cream.png` (cream, for the dark header). Set its
   width to about 120 px. Use the dark version anywhere the background is light.

## Unfinished / next steps
- [ ] **Google Search Console** (owner, free): add `cwgauto.co.za` as a domain
      property, verify it with the TXT record Google gives (add it in Cloudflare
      DNS, without touching the Zoho email records), then submit
      `https://cwgauto.co.za/sitemap.xml`.
- [ ] **Google Business Profile:** set its website to https://cwgauto.co.za. This
      matters most for "mechanic near me" searches. Swap in the exact profile
      link (see the reviews-link entry above).
- [ ] Confirm workshop opening hours, then add `openingHours` to `BUSINESS` in
      `tools/build_page.py`.
- [ ] Optional: a true vector logo file, for print and signage (the current SVG
      holds a picture).
- [ ] Optional: put the logo into the promo video (`tools/make_promo_video.py`
      still draws the name as text).
- [ ] Put the page on WordPress.com (steps above). Someone must sign in to
      WordPress.com first. Check which plan the site is on (video + CSS need paid).
- [ ] Style the theme header (see-through, logo left, menu right) and footer to match.
- [ ] Engine-assembly animation (parts flying together, from the exploded-engine
      image the owner sent): waiting for the image to be saved as a file.
- [ ] Check the WhatsApp button: it assumes 063 972 4186 is on WhatsApp.
- [ ] Check the page on a real phone after it is live.

## How to undo risky changes
- **WordPress page content:** the editor keeps revisions. Open the page →
  Settings sidebar → *Revisions* → restore the version before the paste.
- **Styles:** delete the text in *Additional CSS*. The page itself is unaffected.
- **Media:** deleting files from the Media Library breaks the page. Re-upload
  from `assets/images/` and `video/` if needed.
- **Earlier designs:** in git history, for example
  `git show fc2f808:wordpress/homepage.template.html` (design 4, cinematic) or
  `aa6442a` (design 2) and `17928a8` (design 1).
- **This repo:** every step is a small git commit. `git log` lists them, and
  `git revert <commit>` undoes one safely.
