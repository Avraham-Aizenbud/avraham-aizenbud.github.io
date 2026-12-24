# Avraham Aizenbud's site

The academic site served at https://avraham-aizenbud.github.io/, copied from
https://www.wisdom.weizmann.ac.il/~aizenr/. The old address keeps only the home
page; every other page lives here.

## Working rules

- Work on `main` and push there: GitHub Pages serves `main`.
- After a push, check the live file: wait about two minutes, fetch it with a
  query string such as `?v=<random>` and compare it with the file in the repo.
- Links to the home page point to the old address,
  https://www.wisdom.weizmann.ac.il/~aizenr/. Every other internal link points
  into this site.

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

## File encodings

- Most pages are FrontPage pages in windows-1252. Edit them as bytes or via a
  latin-1 round trip, never by re-encoding the whole file as UTF-8.
- `4Publications/Full_list.html` and `search/index.html` are UTF-8.
- `4Publications/Full_list.tex` has CRLF line endings: read and write it as
  bytes. After changing it, recompile the PDF and commit both.

## Generated files

- `3CV/cv.html` is built from `3CV/cv.tex` by `3CV/make_html.py`; change the
  `.tex` and rebuild both the PDF and the HTML.
- The gallery on `8Other/1Math_Illustrations/3d_models/index.html` is loaded
  from https://rami5743.github.io/3d_pub/ by its `assets/embed.js`; change the
  gallery there, not here.
