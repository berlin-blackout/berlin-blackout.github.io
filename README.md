# Berlin Blackout

A short website for anyone in Berlin on what to do in a long power cut, plus the files worth downloading before one:
https://berlinblackout.com/

- `index.html`: the front page: one PDF to print, the map app for phones, the zip for laptops, and a shopping list.
- `nerds.html`: "More, for the nerdy", linked only from the footer: the radio card, official guides, map data, licences.
- `de/`: the same pages in German (`de/index.html`, `de/nerds.html`, `de/januar-2026.html`). Every page links to its counterpart in the header.
- `berlin/berlin_emergency_map.html`: the offline map (a single HTML file; edited by hand, not built). Its interface is German with `?lang=de` (the German pages link that way), in the German download, or in a German browser; `?lang=en` forces English. The strings are in the dictionary `T` near the top of its main script.
- The map is also a home-screen web app. Its Documents button opens the emergency sheet (in parts) and January 2026 as plain pages in `berlin/docs/en/` and `berlin/docs/de/`, built from `content/<lang>/print/` (`APP_DOCS` in `build.py`; stylesheet `content/app.css`). The list in the map (`DOCS` in its script) must match; `build.py check` says if it does not. The documents are not in the zip, so the button shows only on the web.
- The print screen (`?print=1`) can make the custom emergency sheet as one 4-page PDF instead of printing it: with `?print=1&pdf=1` (web only; the copy in the zip always prints) the button says "Make my PDF", then a card offers "Save or share PDF", "Download PDF" and "Print instead". Page 1 is drawn on the device (html2canvas); pages 2-4 are `berlin/docs/<lang>/sheet-pages.pdf`, which `build.py` makes from the app's "first 48 hours" page with `content/sheet-pages.css` and checks are exactly 3 A4 pages with the whole text (if not, make the type smaller there). The libraries are pinned copies in `berlin/vendor/` (licences in `berlin/vendor/LICENSES.txt`). To make the PDF the default, set `PDF_DEFAULT` to `true` at the top of the map.
- `berlin/sw.js` keeps one release offline: the map, both manifests (`manifest-de.webmanifest` gives the German app its name and `?lang=de`), the icons, the documents, the sheet's PDF pages and the PDF libraries. `build.py` writes the file list with SHA-256 hashes into it, so after editing the map by hand, run `python3 build.py`; `check` fails until you do. A new release is downloaded and verified in full, then used from the next launch or when the reader taps "Update ready". The map shows "Ready offline" only in the home-screen app and only when the worker has confirmed every file is saved; in a browser tab it says "Saved in this browser", because an iPhone's home-screen app has its own storage and must be opened once with internet itself. Caches of abandoned releases are pruned; if an activated release cannot be completed offline, the newest complete older one is used until it can.

Written with an AI model (Claude) and not reviewed by experts. See the warning on each page.

## How it is built

The text lives in Markdown in `content/en/` and `content/de/` (same file names). `build.py` turns it into the HTML pages, which are committed, so GitHub Pages serves `main` as it is with no build step.

```
python3 build.py          # pages, the map app's documents (and the sheet's PDF pages 2-4) and sw.js's release list (needs pandoc and WeasyPrint)
python3 build.py pdfs     # print sheets in downloads/ from content/<lang>/print/ (needs pandoc and WeasyPrint)
python3 build.py check    # every local link, download and rights entry exists; the map app is complete and sw.js current
python3 build.py pack dist  # both downloads for phones and their checksum lists (Python only); add en or de for one
```

- Links to sources are written `[text](src:KEY)` or `[text](src:KEY#page=8)`; the keys are in `content/sources.tsv`. Local files use relative links, so the pages work both online and unzipped from the offline pack.
- `{{size:path}}`, `{{pages:path}}`, `{{zip_url}}` and `{{zip_size}}` in the Markdown are filled in by the build.
- Each page has a `checked:` date in its front matter, shown at the bottom of the page.
- A third-party file goes into `downloads/` only if its licence allows sharing, with an entry in `downloads/RIGHTS.md`. `build.py check` fails otherwise.
- What differs per language (pages made from print sheets, PDF names, bundles, pack list, zip name, footer words) is in `L10N` in `build.py`. German PDFs: `notfallblatt-stromausfall.pdf` and `stromausfall-januar-2026.pdf`; German pack list: `content/pack-de.txt`, giving `berlin-blackout-offline-de.zip`. A change to the English text needs the same change in `content/de/`, and the German emergency sheet must stay at 3 pages: if it runs over, tighten the wording.
- The workflow `.github/workflows/offline-pack.yml` rebuilds both zips on every push to `main` and uploads them to the `offline-pack` release.

The earlier generator (`outage_guide.py`, with its offline-library downloader) is in the git history.

## Data and licences

- Fire stations, police stations and the cool rooms layer come from the State of Berlin's open data: `python3 tools/official_layers.py fetch` saves dated snapshots in `tools/official/`, `apply` writes them into the map (then `python3 build.py`). Only staffed places go in: the professional fire stations and the police section stations; see the script's docstring. Everything else in the map is from OpenStreetMap or the Senate's Kat-Leuchtturm list.
- Code: MIT. Own texts and graphics: CC BY 4.0. Map data and third-party files keep their own licences. Details in `LICENSE`.
