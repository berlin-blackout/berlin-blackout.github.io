# Berlin Blackout

A short website for anyone in Berlin on what to do in a long power cut, plus the files worth downloading before one:
https://berlin-blackout.github.io/

- `index.html`: the front page: one PDF to print, the map app for phones, the zip for laptops, and a shopping list.
- `nerds.html`: "More, for the nerdy", linked only from the footer: the radio card, official guides, map data, licences.
- `de/`: the same pages in German (`de/index.html`, `de/nerds.html`, `de/januar-2026.html`). Every page links to its counterpart in the header.
- `content/berlin_emergency_map.html`: the map, edited by hand: one self-contained HTML file with the whole base map inline. It is the map in the zip, since that has to work opened from a file. `python3 build.py` makes the web map from it with `tools/split_map.py`: `berlin/berlin_emergency_map.html`, a light page (about 0.9 MB gzipped instead of 3 MB) with a simplified core of the base map inline (main roads with names, rail, rivers, larger water, parks and forest; all points, stations, districts and places in full), and `berlin/map-detail.<hash>.json` with the whole base map, which the page fetches after it has drawn the core and uses from zoom 13 and for printing (the print box shows "Preparing your map…" until it is in). Never edit the two built files. The normal map has no print button; printing is the print screen (`?print=1`, linked from the front page). Its interface is German with `?lang=de` (the German pages link that way), in the German download, or in a German browser; `?lang=en` forces English. The strings are in the dictionary `T` near the top of its main script.
- The map is also a home-screen web app. Its Documents button opens the emergency sheet (in parts) and January 2026 as plain pages in `berlin/docs/en/` and `berlin/docs/de/`, built from `content/<lang>/print/` (`APP_DOCS` in `build.py`; stylesheet `content/app.css`). The list in the map (`DOCS` in its script) must match; `build.py check` says if it does not. The documents are not in the zip, so the button shows only on the web.
- `berlin/sw.js` keeps one release offline: the map and its detail file, both manifests (`manifest-de.webmanifest` gives the German app its name and `?lang=de`), the icons and the documents. `build.py` writes the file list with SHA-256 hashes into it, so after editing the map by hand, run `python3 build.py`; `check` fails until you do (also when the web map is older than its source). The detail file's name carries a hash of its content, so a page of one release never loads another release's detail. The previous release's detail file stays in `berlin/` until the next release after (build.py keeps it), and the worker keeps an older release's cache while an open window still needs its detail file, so a tab left open across an update can still load its own. A new release is downloaded and verified in full, then used from the next launch or when the reader taps "Update ready". The map shows "Ready offline" only in the home-screen app and only when the worker has confirmed every file is saved; in a browser tab it says "Saved in this browser", because an iPhone's home-screen app has its own storage and must be opened once with internet itself. Caches of abandoned releases are pruned; if an activated release cannot be completed offline, the newest complete older one is used until it can.

Written with an AI model (Claude) and not reviewed by experts. See the warning on each page.

## How it is built

The text lives in Markdown in `content/en/` and `content/de/` (same file names). `build.py` turns it into the HTML pages, which are committed, so GitHub Pages serves `main` as it is with no build step.

```
python3 build.py          # pages, the web map (from content/berlin_emergency_map.html), the map app's documents and sw.js's release list (needs pandoc)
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
