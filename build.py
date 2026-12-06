#!/usr/bin/env python3
"""Builds the Blackout Berlin site from the Markdown in content/.

  python3 build.py              -> index.html, more.html and start-offline.html (needs pandoc)
  python3 build.py pdfs         -> the print sheets in downloads/ from content/<lang>/print/ (needs pandoc and WeasyPrint)
  python3 build.py check        -> every local link and download in the built pages exists
  python3 build.py pack OUT     -> OUT/blackout-berlin-offline.zip and its checksum list, from content/pack.txt (Python only)

Links to sources are written as [text](src:KEY) or [text](src:KEY#page=N) and resolved from content/sources.tsv.
Local targets are relative paths. The front page is also built as start-offline.html, the start page inside the zip:
the parts between <!-- online --> and <!-- /online --> appear only online, <!-- offline --> parts only in the zip.
Pages are built on a laptop and committed; GitHub Pages serves them as they are.
"""
import csv
import datetime
import hashlib
import html
import io
import re
import subprocess
import sys
import urllib.parse
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
LANGS = {"en": ""}          # language -> output folder ("" = site root). German later: "de": "de/"
PAGES = ["index", "more"]
OFFLINE_START = ("index", "start-offline")   # page built a second time for the zip, and its output name
NAV = [("index.html", "Home"), ("berlin/berlin_emergency_map.html", "Map")]
SITE_URL = "https://blackout-berlin.github.io/"
REPO_URL = "https://github.com/blackout-berlin/blackout-berlin.github.io"
PACK_TAG = "offline-pack"
ZIP_NAME = "blackout-berlin-offline.zip"
MANIFEST_NAME = "blackout-berlin-offline-MANIFEST.txt"
ZIP_URL = f"{REPO_URL}/releases/download/{PACK_TAG}/{ZIP_NAME}"
WARNING = ("Claude Opus 5.5, an AI model, wrote this entire guide. I am not responsible for your safety. "
           "Treat it as an unreviewed guide that may be incorrect. Still, it is better than nothing.")


def sources():
    with open(CONTENT / "sources.tsv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    out = {r["key"]: r for r in rows}
    assert len(out) == len(rows), "duplicate key in sources.tsv"
    return out


def is_local(target):
    return not re.match(r"[a-z]+:", target)


def human_size(n):
    if n < 1e6:
        return f"{max(1, round(n / 1e3))} KB"
    return f"{n / 1e6:.1f} MB" if n < 10e6 else f"{round(n / 1e6)} MB"


def pack_files():
    """(file in the repo, path inside the zip) for each line of content/pack.txt; "a -> b" renames."""
    out = []
    for line in (CONTENT / "pack.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            src, _, dest = line.partition(" -> ")
            out.append((src.strip(), (dest or src).strip()))
    return out


def front_matter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert m, "page needs front matter"
    meta = dict(re.findall(r'^(\w+):\s*"?(.*?)"?\s*$', m.group(1), re.M))
    return meta, text[m.end():]


def zip_bytes(files):
    buf = io.BytesIO()
    write_zip(buf, files)
    return buf.tell()


def resolve(md, src, used):
    def link(m):
        key, anchor = m.group(1), m.group(2) or ""
        assert key in src, f"unknown source key {key!r}"
        target = src[key]["target"]
        if anchor:
            assert anchor.startswith("#page=") and target.split("?")[0].endswith(".pdf"), f"page anchor on a non-PDF: {key}{anchor}"
        if is_local(target):
            assert (ROOT / target).is_file(), f"missing local file for {key}: {target}"
        if key not in used:
            used.append(key)
        return f"({target}{anchor})"
    return re.sub(r"\(src:([\w-]+)(#[^)\s]*)?\)", link, md)


def pdf_pages(path):
    out = subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True, check=True).stdout
    return re.search(r"^Pages:\s+(\d+)", out, re.M).group(1)


def fill(md, src, stats):
    def size(m):
        p = ROOT / m.group(1)
        assert p.is_file(), f"size of missing file {m.group(1)}"
        return human_size(p.stat().st_size)
    md = re.sub(r"\{\{size:([^}]+)\}\}", size, md)
    md = re.sub(r"\{\{pages:([^}]+)\}\}", lambda m: pdf_pages(ROOT / m.group(1)), md)
    for k, v in stats.items():
        md = md.replace("{{" + k + "}}", v)
    used = []
    md = resolve(md, src, used)
    left = re.findall(r"\{\{[^}]*\}\}", md)
    assert not left, f"unfilled placeholders: {left}"
    return md


def pandoc(md):
    return subprocess.run(["pandoc", "-f", "markdown-smart", "-t", "html", "--wrap=none"], input=md, text=True,
                          capture_output=True, check=True).stdout


def variant(md, offline):
    keep, drop = ("offline", "online") if offline else ("online", "offline")
    md = re.sub(rf"<!-- {drop} -->.*?<!-- /{drop} -->\n?", "", md, flags=re.S)
    return re.sub(rf"<!-- /?{keep} -->\n?", "", md)


def page_html(meta, body, name, lang, prefix, offline=False):
    current = ' aria-current="page"'
    home = "Start%20here.html" if offline else "index.html"   # the start page's name inside the zip
    nav = " ".join(f'<a href="{prefix}{home if href == "index.html" else href}"{current if href == name + ".html" else ""}>{text}</a>'
                   for href, text in NAV)
    checked = datetime.date.fromisoformat(meta["checked"]).strftime("%-d %B %Y")
    more = (f'Online at <a href="{SITE_URL}">{SITE_URL}</a>' if offline
            else "" if name == "more" else f'<a href="{prefix}more.html">More, for the nerdy</a>')
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(meta["title"])}</title>
<link rel="stylesheet" href="{prefix}style.css">
</head><body>
<!-- Built by build.py from content/{lang}/{name}.md. Edit that file, not this one. -->
<header class="site"><a class="name" href="{prefix}{home}">Blackout Berlin</a><nav>{nav}</nav></header>
<main>
<h1>{html.escape(meta["title"])}</h1>
<p class="warn">{WARNING}</p>
{body}
</main>
<footer class="site">
<p>Last checked {checked}. {more}</p>
</footer>
</body></html>
"""


def build():
    src = sources()
    files = pack_files()
    stats = {"zip_url": ZIP_URL, "zip_size": human_size(zip_bytes([f for f in files if (ROOT / f[0]).is_file()]))}
    for lang, outdir in LANGS.items():
        prefix = "../" * outdir.count("/")
        jobs = [(name, name, False) for name in PAGES] + [(OFFLINE_START[0], OFFLINE_START[1], True)]
        for name, outname, offline in jobs:
            meta, md = front_matter((CONTENT / lang / f"{name}.md").read_text(encoding="utf-8"))
            body = pandoc(fill(variant(md, offline), src, stats))
            out = ROOT / outdir / f"{outname}.html"
            out.write_text(page_html(meta, body, name, lang, prefix, offline), encoding="utf-8")
            print(f"wrote {out.relative_to(ROOT)}")


# One PDF to print, made from several sheets: (output name, title, parts in content/<lang>/print/; "|" = new page).
BUNDLES = [("blackout-print-sheet.pdf", "Berlin blackout: what to do",
            ["_numbers.md", "first-48-hours.md", "|", "making-water-safe.md"])]
BUNDLE_ONLY = {"first-48-hours.md", "making-water-safe.md"}   # shipped only inside the bundle, not as their own PDFs
PAGE_BREAK = '\n\n<div style="page-break-before: always"></div>\n\n'


def run_pandoc_pdf(md_text, out):
    subprocess.run(["pandoc", "-f", "markdown-smart", "--pdf-engine=weasyprint", "--standalone",
                    "--css", str(CONTENT / "print.css"), "-o", str(out)], input=md_text, text=True, check=True)
    print(f"wrote {out.relative_to(ROOT)}")


def pdfs():
    """Each sheet in content/<lang>/print/*.md becomes a PDF, except parts of bundles (BUNDLE_ONLY and files starting with _)."""
    for lang in LANGS:
        folder = CONTENT / lang / "print"
        for md in sorted(folder.glob("[!_]*.md")):
            if md.name in BUNDLE_ONLY:
                continue
            run_pandoc_pdf(md.read_text(encoding="utf-8"), ROOT / "downloads" / (md.stem + ".pdf"))
        for name, title, parts in BUNDLES:
            bodies = []
            for part in parts:
                if part == "|":
                    bodies.append(PAGE_BREAK)
                    continue
                text = (folder / part).read_text(encoding="utf-8")
                if text.startswith("---\n"):
                    meta, text = front_matter(text)
                    text = f"# {meta['title']} {{.sheet}}\n\n" + text.replace("\n# ", "\n## ")
                bodies.append(text)
            md = f'---\ntitle: "{title}"\n---\n\n' + "\n\n".join(bodies)
            run_pandoc_pdf(md, ROOT / "downloads" / name)


def check():
    bad = []
    for lang, outdir in LANGS.items():
        for name in PAGES:   # the zip's start page is checked against the zip's contents below
            page = ROOT / outdir / f"{name}.html"
            for href in re.findall(r'(?:href|src)="([^"]+)"', page.read_text(encoding="utf-8")):
                href = html.unescape(href)
                if is_local(href) and not href.startswith("#"):
                    target = (page.parent / href.split("#")[0]).resolve()
                    if not target.exists():
                        bad.append(f"{page.name}: {href}")
    rights = (ROOT / "downloads/RIGHTS.md").read_text(encoding="utf-8")
    for f in sorted((ROOT / "downloads").iterdir()):
        if f.name != "RIGHTS.md" and f"`{f.name}`" not in rights:
            bad.append(f"downloads/{f.name} has no entry in RIGHTS.md")
    for f, dest in pack_files():
        if f.startswith("downloads/") and f"`{Path(f).name}`" not in rights:
            bad.append(f"{f} is packed but has no entry in RIGHTS.md")
    dests = [d for _, d in pack_files()]
    zipped = set(dests)
    start = (ROOT / f"{OFFLINE_START[1]}.html").read_text(encoding="utf-8")
    for href in re.findall(r'(?:href|src)="([^"]+)"', start):
        href = urllib.parse.unquote(html.unescape(href).split("#")[0])
        if href and is_local(href) and href not in zipped:
            bad.append(f"start page inside the zip links to {href}, which is not in the zip")
    for b in bad:
        print("BROKEN", b, file=sys.stderr)
    if bad:
        sys.exit(1)
    print("all local links, downloads and rights entries are in place")


def write_zip(fileobj, files):
    """PDFs and PNGs are already compressed, so they are stored as they are."""
    with zipfile.ZipFile(fileobj, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f, dest in files:
            kind = zipfile.ZIP_STORED if f.endswith((".pdf", ".png")) else zipfile.ZIP_DEFLATED
            z.write(ROOT / f, f"blackout-berlin/{dest}", compress_type=kind)


def pack(out):
    files = pack_files()
    missing = [f for f, _ in files if not (ROOT / f).is_file()]
    assert not missing, f"files promised in content/pack.txt are missing: {missing}"
    check()
    today = datetime.date.today().isoformat()
    lines = [f"Blackout Berlin download for phones, built {today}", f"From {REPO_URL}", "", "sha256  bytes  file in the zip"]
    for f, dest in files:
        data = (ROOT / f).read_bytes()
        lines.append(f"{hashlib.sha256(data).hexdigest()}  {len(data)}  blackout-berlin/{dest}")
    manifest = "\n".join(lines) + "\n"
    out.mkdir(parents=True, exist_ok=True)
    tmp = out / (ZIP_NAME + ".part")
    with open(tmp, "wb") as fh:
        write_zip(fh, files)
    tmp.rename(out / ZIP_NAME)
    zsum = hashlib.sha256((out / ZIP_NAME).read_bytes()).hexdigest()
    (out / MANIFEST_NAME).write_text(manifest + f"\nZip: {zsum}  {ZIP_NAME}\n", encoding="utf-8")
    print(f"wrote {out / ZIP_NAME} ({human_size((out / ZIP_NAME).stat().st_size)}, {len(files)} files) and {out / MANIFEST_NAME}")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build()
    elif cmd == "pdfs":
        pdfs()
    elif cmd == "check":
        check()
    elif cmd == "pack" and len(sys.argv) == 3:
        pack(Path(sys.argv[2]).expanduser().resolve())
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
