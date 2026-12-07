# CWG Auto website – handover

Anyone (person or AI agent) should be able to continue from this file alone.

## What has been done (newest first)

### 2026-12-07 (later): design 2 + movement
- The owner said the first design "looks horrible" and asked for a different layout
  with no photo used twice. **Design 2** replaced it:
  - Mostly light (white / warm grey) with black text and CWG orange.
  - Split hero: text on the left, big photo on the right.
  - Stats band, alternating service rows, a 2 × 2 workshop grid, a fleet
    photo strip, a wide team photo, review cards and an orange contact section.
  - **Every photo appears once.** `tools/build_page.py` now warns if one repeats.
  - Three near-copies were removed from `assets/images/`: a second photo of
    truck 63 and two extra team photos. 14 photos remain, and all are used.
- The owner then asked for "movements and creative dynamics". Added:
  - `wordpress/animations.css`: the hero animates in on load. An orange services
    ticker scrolls sideways. Photos wipe, pop or rise into view as you scroll,
    and photos, cards and buttons react on hover. The Call button pulses.
  - A **parallax** breakdown banner: the photo stays still while the page scrolls.
    This is built into WordPress, so it needs no CSS.
  - Each page section has a class name (`cwg-hero`, `cwg-services`…) that
    the CSS uses to find it.
  - Everything is switched off for visitors who ask their device for reduced
    motion. Browsers that don't support scroll animations just show the content.

### 2026-12-07 (earlier)
- First homepage design (dark), WordPress-block build pipeline, photos
  resized with GPS data stripped (`tools/prepare_images.py`).
- Contact details come from the **official letterhead**. It is newer than the
  company profile, so where they differ the letterhead wins:
  - Emails: `admin@cwgauto.co.za` (admin), `charlton@cwgauto.co.za` (finance).
    The profile says `.com`; that is out of date.
  - Address: **8 Kinnear Street**, Beaufort West (the profile says "Kinear").
  - Phones: 063 972 4186 (main, used on all Call buttons), 071 747 2814.

## How the project works (plain language)

WordPress saves every page as HTML with special comments such as
`<!-- wp:heading -->`. Those comments mark each "block" (heading, image,
button…), so the page stays editable with clicks in the WordPress editor.

```
wordpress/homepage.template.html   <- EDIT THIS: text, layout, colours
        |
        |  python tools/build_page.py
        v
wordpress/homepage.html            <- paste into WordPress (photos point at Media Library)
preview/index.html                 <- look at it locally (photos point at assets/images)

wordpress/animations.css           <- movement; paste into WordPress "Additional CSS"
```

- `{{img:file.jpg}}` in the template is a photo placeholder.
- Only standard WordPress blocks are used, with colours set on each block, so
  the page looks complete even without `animations.css`.
- Sections, top to bottom, with their CSS class and link anchor:
  hero (`cwg-hero`) → services ticker (`cwg-marquee`) → stats (`cwg-stats`) →
  services (`cwg-services`, `#services`) → who we work for (`cwg-audience`) →
  breakdown banner (`cwg-banner`) → workshop (`cwg-workshop`, `#workshop`) →
  fleet photos (`cwg-fleet`, `#work`) → team (`cwg-team`, `#team`) →
  reviews (`cwg-reviews`, `#reviews`) → contact (`cwg-contact`, `#contact`).
  For menu links use e.g. `/#services`.
- Do not put ordinary HTML comments (`<!-- note -->`) between blocks in the
  template. WordPress would show them as a stray "Classic" block. Only the
  `<!-- ==== label ==== -->` lines are safe, because the build removes them.

### Preview locally
```
python -m http.server 8790
```
Then open http://localhost:8790/preview/index.html. (`.claude/launch.json` does
the same for the Claude app's browser.) The preview header and fonts are only
stand-ins. On WordPress the theme supplies the header, footer and fonts.
The scroll animations need Chrome, Edge or Safari 26+ to be seen.

## Deploying to WordPress.com

Site: https://asandagwala-ydewp.wordpress.com (admin: `/wp-admin/`).

1. **Upload the photos:** WP Admin → Media → Add New → drag in all 14 files from
   `assets/images/`.
2. **Check one photo's address** in the Media Library. It should look like
   `.../wp-content/uploads/2026/12/cwg-team-smiling.jpg`. If the year or month
   differs, change `MEDIA_BASE_URL` in `tools/build_page.py` and run
   `python tools/build_page.py`.
3. **Open the homepage in the editor** → ⋮ (top right) → *Code editor* →
   select all → paste the whole of `wordpress/homepage.html` → *Exit code
   editor* → *Save / Update*.
4. If any block says "This block contains unexpected or invalid content",
   click *Attempt block recovery*.
5. **Animations:** Appearance → Editor → Styles → ⋮ → *Additional CSS* → paste
   all of `wordpress/animations.css` → Save. **This needs a WordPress.com plan
   that includes custom CSS.** Without one, everything works except the
   movement. The parallax banner still works.
6. Logo: Site Editor → Header → Site Logo block → upload the new logo.

## Unfinished / next steps
- [ ] Put the page on WordPress.com (steps above). Someone must sign in to
      WordPress.com first. Find out which plan the site is on (step 5).
- [ ] **New logo file needed.** The new logo is the "CWG / — AUTO —" wordmark
      on the letterhead. We only have a screenshot, not the file. Ask for a PNG
      (transparent background, plus a white version for dark backgrounds).
      The old gear logo in the profile is no longer used.
- [ ] Style the theme header and footer to match (white header, black text,
      orange accents) in Site Editor → Styles.
- [ ] Link the real Google Business profile from the reviews section.
- [ ] Check the WhatsApp button: it assumes 063 972 4186 is on WhatsApp.
- [ ] Check the page on a real phone after it is live.

## How to undo risky changes
- **WordPress page content:** the editor keeps revisions. Open the page →
  Settings sidebar → *Revisions* → restore the version before the paste.
- **Animations:** delete the text in *Additional CSS* (or a single section of
  it). The page itself is unaffected.
- **Photos:** deleting them from the Media Library breaks the page. Re-upload
  from `assets/images/` if needed.
- **Design 1:** still in git history (commit `17928a8`), for example
  `git show 17928a8:wordpress/homepage.template.html`.
- **This repo:** every step is a small git commit. `git log` lists them, and
  `git revert <commit>` undoes one safely.
