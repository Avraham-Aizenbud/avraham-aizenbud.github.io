# Avraham Aizenbud's site

The academic site served at https://avraham-aizenbud.github.io/, copied from
https://www.wisdom.weizmann.ac.il/~aizenr/. The old address keeps only the home
page. Every other page lives here.

## Working rules

- Work on `main` and push there: GitHub Pages serves `main`.
- After a push, check the live file: wait about two minutes, fetch it with a
  query string such as `?v=<random>` and compare it with the file in the repo.
- Links to the home page point to the old address,
  https://www.wisdom.weizmann.ac.il/~aizenr/. Every other internal link points
  into this site.
- Only the English home page lives at the old address. The Hebrew home page
  is this site's root with `?lang=he`. `lang.js` sends a home link there in
  Hebrew, the old address's Hebrew flag leads there, and the English flag of
  this site's home page leads back to the old address. The copy of the home
  page for the old address is `index.html` with every relative link made
  absolute into this site and the service worker's registration removed.

## Search index: rebuild it after every change to a page

The search boxes send the query to `search/`, which searches
`search/index.json`, the text of every page of the site, and `search/pdf.json`,
the text of every PDF. These files do not update themselves. After any change
to the text of a page, or after adding, moving or removing a page or a PDF,
run from the repository's root (it needs `pdftotext`, from poppler-utils)

    python3 search/make_index.py

and commit `search/index.json` and `search/pdf.json` together with the change.
The script also reads the 3D models' pages from https://rami5743.github.io/3d_pub/
(each model is found at `3d_models/model.html?m=<name>`), so run it again
after a model is added or changed there.

## Two languages

Every page is in American English and in Hebrew, following the
`bilingual-page` skill of https://github.com/Rami5743/AI_TOOLS with one
difference: the default language is English. `lang.css` and `lang.js` at the
root carry the machinery: the bare address is English, `?lang=he` is Hebrew,
the flags in the blue header switch in place, and links to other pages of
the site carry the language by themselves.

- Every text a visitor reads is written twice, as `data-l="he"` and
  `data-l="en" lang="en-US"` twins. A text added or changed in one language
  is added or changed in the other in the same commit.
- Titles of papers and of talks, journal names, names of people, code and
  formulas are written once. Inside the Hebrew version each such Latin-script
  item is in an element marked `translate="no"`.
- A page's title is on `<html>` as `data-title-he` and `data-title-en`.
- Without the script a page shows English: `<html lang="en-US" dir="ltr">`
  and the English `<title>`.
- A new page copies the head (`lang.css`, `lang.js`, the `<html>` tag) and
  the header of an existing page.
- Check a page with the skill's `scripts/check_bilingual.js`. The skill takes
  Hebrew as the default, so on this site four of its lines fail by design:
  "bare address is Hebrew", "the title changes with the language", "the
  English flag switches in place and the address becomes ?lang=en" and "the
  Hebrew flag returns to the bare address". Every other line must be ok.

## File encodings

- Every page is UTF-8.
- `4Publications/Full_list.tex` has CRLF line endings: read and write it as
  bytes. After changing it, recompile the PDF and commit both.

## Generated files

- `3CV/cv.html` is built from `3CV/cv.tex` by `3CV/make_html.py`, with the
  Hebrew from `3CV/cv_he.json`. Change the `.tex` (and the Hebrew of what
  changed) and rebuild both the PDF and the HTML.
- The gallery on `8Other/1Math_Illustrations/3d_models/index.html` is loaded
  from https://rami5743.github.io/3d_pub/ by its `assets/embed.js`, so change the
  gallery there, not here. The same script shows each model's page in
  `3d_models/model.html?m=<name>`. With `data-lang="follow"` both follow the
  page's language, and `data-default-lang="en"` tells them the site's default.
