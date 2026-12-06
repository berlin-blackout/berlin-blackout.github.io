#!/usr/bin/env python3
"""Builds the Berlin Blackout site from the Markdown in content/.

  python3 build.py              -> the pages, English at the root and German in de/ (needs pandoc)
  python3 build.py pdfs         -> the print sheets in downloads/ from content/<lang>/print/ (needs pandoc and WeasyPrint)
  python3 build.py check        -> every local link and download in the built pages exists
  python3 build.py pack OUT [LANG] -> OUT/berlin-blackout-offline.zip and OUT/berlin-blackout-offline-de.zip with their
                                   checksum lists, from content/pack.txt and content/pack-de.txt (Python only)

Links to sources are written as [text](src:KEY) or [text](src:KEY#page=N) and resolved from content/sources.tsv.
Local targets in sources.tsv are relative to the site root; the build adds "../" for pages in de/.
Each language has its own print pages, PDFs and zip (L10N below). The zip (content/pack.txt) holds the PDFs and the map under plain numbered names, no web page.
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
LANGS = {"en": "", "de": "de/"}   # language -> output folder ("" = site root)
PAGES = ["index", "nerds"]
NAV = []   # the site name in the header links home
SITE_URL = "https://berlin-blackout.github.io/"
REPO_URL = "https://github.com/berlin-blackout/berlin-blackout.github.io"
PACK_TAG = "offline-pack"
MONTHS_DE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]

# What differs between the languages. print_pages: print sheets also published as web pages (page name -> file in
# content/<lang>/print/); a page and its translation share that file, which is how the language switch pairs them.
# pdf_names: sheet -> PDF name in downloads/ (default: the sheet's own name). bundles: one PDF to print, made from
# several sheets: (output name, title, parts; "|" = new page). pack: the file list for the download for phones.
L10N = {
    "en": {
        "print_pages": {"january-2026": "case-study-jan-2026.md"},
        "pdf_names": {},
        "bundles": [("blackout-print-sheet.pdf", "Berlin blackout: what to do",
                     ["_numbers.md", "first-48-hours.md", "|", "making-water-safe.md"])],
        "pack": "pack.txt", "zip": "berlin-blackout-offline.zip", "manifest": "berlin-blackout-offline-MANIFEST.txt",
        "manifest_head": "Berlin Blackout download for phones, built {date}",
        "switch": "Deutsch", "checked": "Last checked {date}.", "more": "More, for the nerdy", "online": "Online at",
    },
    "de": {
        "print_pages": {"januar-2026": "case-study-jan-2026.md"},
        "pdf_names": {"case-study-jan-2026.md": "stromausfall-januar-2026.pdf"},
        "bundles": [("notfallblatt-stromausfall.pdf", "Stromausfall in Berlin: was tun",
                     ["_numbers.md", "first-48-hours.md", "|", "making-water-safe.md"])],
        "pack": "pack-de.txt", "zip": "berlin-blackout-offline-de.zip", "manifest": "berlin-blackout-offline-de-MANIFEST.txt",
        "manifest_head": "Berlin Blackout, Download fürs Handy, erstellt am {date}",
        "switch": "English", "checked": "Zuletzt geprüft am {date}.", "more": "Mehr für Nerds", "online": "Online unter",
    },
}


def zip_url(lang):
    return f"{REPO_URL}/releases/download/{PACK_TAG}/{L10N[lang]['zip']}"


def fmt_date(iso, lang):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day}. {MONTHS_DE[d.month - 1]} {d.year}" if lang == "de" else d.strftime("%-d %B %Y")


def site_pages(lang):
    """(page name, key shared with its translation) for every page of one language."""
    return [(n, n) for n in PAGES] + [(n, f) for n, f in L10N[lang]["print_pages"].items()]


def counterpart(lang, key):
    """The other language and the name of its page with the same key."""
    other = next(l for l in LANGS if l != lang)
    return other, next(n for n, k in site_pages(other) if k == key)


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


def pack_files(lang="en"):
    """(file in the repo, path inside the zip) for each line of the language's pack list; "a -> b" renames."""
    out = []
    for line in (CONTENT / L10N[lang]["pack"]).read_text(encoding="utf-8").splitlines():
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


def resolve(md, src, used, prefix=""):
    def link(m):
        key, anchor = m.group(1), m.group(2) or ""
        assert key in src, f"unknown source key {key!r}"
        target = src[key]["target"]
        if anchor:
            assert anchor.startswith("#page=") and target.split("?")[0].endswith(".pdf"), f"page anchor on a non-PDF: {key}{anchor}"
        if is_local(target):
            assert (ROOT / target.split("?")[0]).is_file(), f"missing local file for {key}: {target}"
            target = prefix + target
        if key not in used:
            used.append(key)
        return f"({target}{anchor})"
    return re.sub(r"\(src:([\w-]+)(#[^)\s]*)?\)", link, md)


def pdf_pages(path):
    out = subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True, check=True).stdout
    return re.search(r"^Pages:\s+(\d+)", out, re.M).group(1)


def fill(md, src, stats, prefix=""):
    def size(m):
        p = ROOT / m.group(1)
        assert p.is_file(), f"size of missing file {m.group(1)}"
        return human_size(p.stat().st_size)
    md = re.sub(r"\{\{size:([^}]+)\}\}", size, md)
    md = re.sub(r"\{\{pages:([^}]+)\}\}", lambda m: pdf_pages(ROOT / m.group(1)), md)
    for k, v in stats.items():
        md = md.replace("{{" + k + "}}", v)
    used = []
    md = resolve(md, src, used, prefix)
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


def page_html(meta, body, name, lang, prefix, offline=False, key=None):
    t = L10N[lang]
    current = ' aria-current="page"'
    home = "Start%20here.html" if offline else "./"   # front pages are linked as folders, so addresses end in "/"
    nav = " ".join(f'<a href="{home if href == "index.html" else href}"{current if href == name + ".html" else ""}>{text}</a>'
                   for href, text in NAV)
    alt = ""
    if not offline:   # the same page in the other language
        other, oname = counterpart(lang, key or name)
        ohref = (prefix + LANGS[other] or "./") if oname == "index" else prefix + LANGS[other] + oname + ".html"
        nav += f'<a class="lang" href="{ohref}" hreflang="{other}" lang="{other}">{t["switch"]}</a>'
        alt = f'\n<link rel="alternate" hreflang="{other}" href="{ohref}">'
    checked = fmt_date(meta["checked"], lang)
    more = (f'{t["online"]} <a href="{SITE_URL}">{SITE_URL}</a>' if offline
            else "" if name == "nerds" else f'<a href="nerds.html">{t["more"]}</a>')
    source = f"content/{lang}/print/{key}" if key and key != name else f"content/{lang}/{name}.md"
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(meta["title"])}</title>
<link rel="stylesheet" href="{prefix}style.css">
<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{prefix}favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png">{alt}
</head><body>
<!-- Built by build.py from {source}. Edit that file, not this one. -->
<header class="site"><a class="name" href="{home}">Berlin Blackout</a><nav>{nav}</nav></header>
<main>
<h1>{html.escape(meta["title"])}</h1>
{body}
</main>
<footer class="site">
<p>{t["checked"].format(date=checked)} {more}</p>
</footer>
</body></html>
"""


def build():
    src = sources()
    for lang, outdir in LANGS.items():
        prefix = "../" * outdir.count("/")
        files = pack_files(lang)
        stats = {"zip_url": zip_url(lang), "zip_size": human_size(zip_bytes([f for f in files if (ROOT / f[0]).is_file()]))}
        print_pages = L10N[lang]["print_pages"]
        checked = front_matter((CONTENT / lang / "index.md").read_text(encoding="utf-8"))[0]["checked"]
        for name, key in site_pages(lang):
            offline = False
            if name in print_pages:
                meta, md = front_matter((CONTENT / lang / "print" / print_pages[name]).read_text(encoding="utf-8"))
                meta.setdefault("checked", checked)
                md = md.replace("\n# ", "\n## ")
            else:
                meta, md = front_matter((CONTENT / lang / f"{name}.md").read_text(encoding="utf-8"))
            body = pandoc(fill(variant(md, offline), src, stats, prefix))
            out = ROOT / outdir / f"{name}.html"
            out.parent.mkdir(exist_ok=True)
            out.write_text(page_html(meta, body, name, lang, prefix, offline, key), encoding="utf-8")
            print(f"wrote {out.relative_to(ROOT)}")


BUNDLE_ONLY = {"first-48-hours.md", "making-water-safe.md"}   # shipped only inside the bundle, not as their own PDFs
PAGE_BREAK = '\n\n<div style="page-break-before: always"></div>\n\n'


def run_pandoc_pdf(md_text, out, lang="en"):
    subprocess.run(["pandoc", "-f", "markdown-smart", "--pdf-engine=weasyprint", "--standalone", "-M", f"lang={lang}",
                    "--css", str(CONTENT / "print.css"), "-o", str(out)], input=md_text, text=True, check=True)
    print(f"wrote {out.relative_to(ROOT)}")


def pdfs():
    """Each sheet in content/<lang>/print/*.md becomes a PDF, except parts of bundles (BUNDLE_ONLY and files starting with _)."""
    for lang in LANGS:
        folder = CONTENT / lang / "print"
        names = L10N[lang]["pdf_names"]
        for md in sorted(folder.glob("[!_]*.md")):
            if md.name in BUNDLE_ONLY:
                continue
            run_pandoc_pdf(md.read_text(encoding="utf-8"), ROOT / "downloads" / names.get(md.name, md.stem + ".pdf"), lang)
        for name, title, parts in L10N[lang]["bundles"]:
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
            run_pandoc_pdf(md, ROOT / "downloads" / name, lang)


def check():
    bad = []
    for lang, outdir in LANGS.items():
        for name, _ in site_pages(lang):
            page = ROOT / outdir / f"{name}.html"
            for href in re.findall(r'(?:href|src)="([^"]+)"', page.read_text(encoding="utf-8")):
                href = html.unescape(href)
                if is_local(href) and not href.startswith("#"):
                    path = re.split(r"[?#]", href)[0]
                    target = (page.parent / (path + "index.html" if path.endswith("/") else path)).resolve()
                    if not target.exists():
                        bad.append(f"{outdir}{page.name}: {href}")
    rights = (ROOT / "downloads/RIGHTS.md").read_text(encoding="utf-8")
    for f in sorted((ROOT / "downloads").iterdir()):
        if f.name != "RIGHTS.md" and f"`{f.name}`" not in rights:
            bad.append(f"downloads/{f.name} has no entry in RIGHTS.md")
    for lang in LANGS:
        dests = []
        for f, dest in pack_files(lang):
            dests.append(dest)
            if f.startswith("downloads/") and f"`{Path(f).name}`" not in rights:
                bad.append(f"{f} is packed ({L10N[lang]['pack']}) but has no entry in RIGHTS.md")
        if len(set(dests)) != len(dests):
            bad.append(f"{L10N[lang]['pack']} puts two files at the same path")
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
            z.write(ROOT / f, f"berlin-blackout/{dest}", compress_type=kind)


def pack(out, langs=None):
    check()
    out.mkdir(parents=True, exist_ok=True)
    today = datetime.date.today().isoformat()
    for lang in langs or LANGS:
        t = L10N[lang]
        files = pack_files(lang)
        missing = [f for f, _ in files if not (ROOT / f).is_file()]
        assert not missing, f"files promised in content/{t['pack']} are missing: {missing}"
        lines = [t["manifest_head"].format(date=today), f"From {REPO_URL}", "", "sha256  bytes  file in the zip"]
        for f, dest in files:
            data = (ROOT / f).read_bytes()
            lines.append(f"{hashlib.sha256(data).hexdigest()}  {len(data)}  berlin-blackout/{dest}")
        manifest = "\n".join(lines) + "\n"
        zname = t["zip"]
        tmp = out / (zname + ".part")
        with open(tmp, "wb") as fh:
            write_zip(fh, files)
        tmp.rename(out / zname)
        zsum = hashlib.sha256((out / zname).read_bytes()).hexdigest()
        (out / t["manifest"]).write_text(manifest + f"\nZip: {zsum}  {zname}\n", encoding="utf-8")
        print(f"wrote {out / zname} ({human_size((out / zname).stat().st_size)}, {len(files)} files) and {out / t['manifest']}")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build()
    elif cmd == "pdfs":
        pdfs()
    elif cmd == "check":
        check()
    elif cmd == "pack" and len(sys.argv) in (3, 4):
        pack(Path(sys.argv[2]).expanduser().resolve(), sys.argv[3:] or None)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
