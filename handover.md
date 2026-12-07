# CWG Auto website – handover

Anyone (person or AI agent) should be able to continue from this file alone.

## What has been done (newest first)

### 2026-12-07
- Built the new **homepage design** as WordPress blocks
  (`wordpress/homepage.template.html`), with a script that turns it into the
  file to paste into WordPress plus a local preview.
- Look and feel is based on the company profile (Canva: "Black and Orange
  Simple Car Workshop Presentation"): dark asphalt black, charcoal and CWG
  orange (`#f47a20`).
- Contact details come from the **official letterhead**. It is newer than the
  profile, so where they differ the letterhead wins:
  - Emails: `admin@cwgauto.co.za` (admin), `charlton@cwgauto.co.za` (finance).
    The profile says `.com`; that is out of date.
  - Address: **8 Kinnear Street**, Beaufort West (the profile says "Kinear").
  - Phones: 063 972 4186 (main, 24/7 button), 071 747 2814.
- 17 real photos resized for the web into `assets/images/`
  (`tools/prepare_images.py`). The script also strips hidden GPS data from the photos.
- **Not done yet:** the page is not on WordPress.com yet (see "Unfinished").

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
```

- `{{img:file.jpg}}` in the template is a photo placeholder.
- The page uses only standard WordPress blocks with colours set on each
  block, because custom CSS needs a paid WordPress.com plan.
- Page sections: hero → orange facts strip → About → Services (3 cards) →
  Facilities → photo grid → Team & community → Google reviews → Contact.
- Section links: `#about`, `#services`, `#work`, `#team`, `#reviews`, `#contact`.
  Use them in the WordPress menu, e.g. `/#services`.

### Preview locally
```
python -m http.server 8790
```
Then open http://localhost:8790/preview/index.html. (`.claude/launch.json` does
the same for the Claude app's browser.) The preview header and fonts are only
stand-ins. On WordPress the theme supplies the header, footer and fonts.

## Deploying to WordPress.com

Site: https://asandagwala-ydewp.wordpress.com (admin: `/wp-admin/`).

1. **Upload the photos:** WP Admin → Media → Add New → drag in every file from
   `assets/images/`.
2. **Check one photo's address** in the Media Library. It should look like
   `.../wp-content/uploads/2026/12/cwg-team.jpg`. If the year or month differs, change
   `MEDIA_BASE_URL` in `tools/build_page.py` and run `python tools/build_page.py`.
3. **Open the homepage in the editor** → ⋮ (top right) → *Code editor* →
   select all → paste the whole of `wordpress/homepage.html` → *Exit code
   editor* → *Save / Update*.
4. If any block says "This block contains unexpected or invalid content",
   click *Attempt block recovery*.
5. Logo: Site Editor → Header → Site Logo block → upload the new logo.

## Unfinished / next steps
- [ ] Put the page on WordPress.com (steps above). Someone must sign in to
      WordPress.com first.
- [ ] **New logo file needed.** The new logo is the "CWG / — AUTO —" wordmark
      on the letterhead. We only have a screenshot, not the file. Ask for a PNG
      (transparent background, ideally a white version for dark backgrounds).
      The old gear logo in the profile is no longer used.
- [ ] Style the theme header and footer to match (dark background, orange accent)
      in Site Editor → Styles.
- [ ] Link the real Google Business profile from the reviews section.
- [ ] Check the WhatsApp button: it assumes 063 972 4186 is on WhatsApp.

## How to undo risky changes
- **WordPress page content:** the editor keeps revisions. Open the page →
  Settings sidebar → *Revisions* → restore the version before the paste.
- **Photos:** deleting them from the Media Library breaks the page. Re-upload
  from `assets/images/` if needed.
- **This repo:** every step is a small git commit. `git log` lists them, and
  `git revert <commit>` undoes one safely.
