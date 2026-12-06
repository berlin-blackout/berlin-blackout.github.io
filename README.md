# Blackout Berlin

A short website for anyone in Berlin on what to do in a long power cut, plus the files worth downloading before one:
https://blackout-berlin.github.io/

- `index.html`: the front page: one PDF to print, one download for phones, and a shopping list.
- `more.html`: "More, for the nerdy", linked only from the footer: the radio card, official guides, map data, licences.
- `berlin/berlin_emergency_map.html`: the offline map (a single HTML file; edited by hand, not built).
- `start-offline.html`: the front page as built for the start page inside the download (`Start here.html`).

Written with an AI model (Claude) and not reviewed by experts. See the warning on each page.

## How it is built

The text lives in Markdown in `content/en/`. `build.py` turns it into the HTML pages, which are committed, so GitHub Pages serves `main` as it is with no build step.

```
python3 build.py          # pages (needs pandoc)
python3 build.py pdfs     # print sheets in downloads/ from content/en/print/ (needs pandoc and WeasyPrint)
python3 build.py check    # every local link, download and rights entry exists
python3 build.py pack dist  # the download for phones and its checksum list, from content/pack.txt (Python only)
```

- Links to sources are written `[text](src:KEY)` or `[text](src:KEY#page=8)`; the keys are in `content/sources.tsv`. Local files use relative links, so the pages work both online and unzipped from the offline pack.
- `{{size:path}}`, `{{pages:path}}`, `{{zip_url}}` and `{{zip_size}}` in the Markdown are filled in by the build. In `index.md`, text between `<!-- online -->` markers appears only on the website, text between `<!-- offline -->` markers only in the download.
- Each page has a `checked:` date in its front matter, shown at the bottom of the page.
- A third-party file goes into `downloads/` only if its licence allows sharing, with an entry in `downloads/RIGHTS.md`. `build.py check` fails otherwise.
- The workflow `.github/workflows/offline-pack.yml` rebuilds the zip on every push to `main` and uploads it to the `offline-pack` release.
- A German version would go in `content/de/`, with an entry in `LANGS` in `build.py`.

The earlier generator (`outage_guide.py`, with its offline-library downloader) is in the git history.
