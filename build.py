#!/usr/bin/env python3
"""Builds the Berlin Blackout site from the Markdown in content/.

  python3 build.py              -> the pages, English at the root and German in de/, the map app's documents in
                                   berlin/docs/ (with the sheet's pages 2-4 as PDFs) and the release list in
                                   berlin/sw.js (needs pandoc and WeasyPrint)
  python3 build.py pdfs         -> the print sheets in downloads/ from content/<lang>/print/ (needs pandoc and WeasyPrint)
  python3 build.py check        -> every local link and download in the built pages exists
  python3 build.py pack OUT [LANG] -> OUT/berlin-blackout-offline.zip and OUT/berlin-blackout-offline-de.zip with their
                                   checksum lists, from content/pack.txt and content/pack-de.txt (Python only)

Links to sources are written as [text](src:KEY) or [text](src:KEY#page=N) and resolved from content/sources.tsv.
Local targets in sources.tsv are relative to the site root; the build adds "../" for pages in de/.
Each language has its own print pages, PDFs and zip (L10N below). The zip (content/pack.txt) holds the PDFs and the map under plain numbered names, no web page.
Pages are built on a laptop and committed; GitHub Pages serves them as they are.

The map (berlin/berlin_emergency_map.html) is a home-screen web app. Its documents are built from the same print sheets
into berlin/docs/<lang>/ (APP_DOCS), and its service worker berlin/sw.js precaches one release: the files in
app_files() with their SHA-256, written by build() between the markers in sw.js. Edit the map by hand, then rebuild,
or `check` fails because the release list no longer matches the files.
The map's print screen can also make the custom emergency sheet as one PDF (?print=1&pdf=1): page 1 is drawn in the
browser, pages 2-4 are berlin/docs/<lang>/sheet-pages.pdf (SHEET_PDF, made here from the app's first-48-hours page with
content/sheet-pages.css, before the release list is written; exactly 3 A4 pages or the build stops). It uses pdf-lib and
html2canvas from berlin/vendor/ (APP_VENDOR: versioned names, licences in berlin/vendor/LICENSES.txt and RIGHTS.md).
"""
import csv
import json
import datetime
import hashlib
import html
import io
import re
import shutil
import subprocess
import sys
import urllib.parse
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
LANGS = {"en": "", "de": "de/"}   # language -> output folder ("" = site root)
PAGES = ["index", "nerds"]
NAV = []   # the site name in the header links home
SITE_URL = "https://berlinblackout.com/"
REPO_URL = "https://github.com/berlin-blackout/berlin-blackout.github.io"
# Anonymous visit counting with GoatCounter (on berlinblackout.com, and the old github.io address) (dashboard: https://cian.goatcounter.com): no cookies, no outside script.
# Sends only the page address (with ?print= and ?lang= kept, " (app)" for the home-screen app), the site a visitor
# came from (or the ?ref= tag of a shared link), and named events (downloads of .zip/.pdf links, "print area" and "pdf made" from the map). Nothing is sent from copies
# on a device (the zip), localhost or any other host. The same block goes into every site page and, between the
# markers, into the map; build.py check says when the map's copy is out of date.
COUNT_JS = """<!-- count: written by build.py (COUNT_JS); edit it there -->
<script>
(function () {
  if (!/^((www\\.)?berlinblackout\\.com|berlin-blackout\\.github\\.io)$/.test(location.hostname)) return;
  function send(p, ev) {
    try {
      var r = document.referrer && new URL(document.referrer).hostname !== location.hostname ? document.referrer : "";
      var u = "https://cian.goatcounter.com/count?p=" + encodeURIComponent(p) + (ev ? "&e=true" : "&r=" + encodeURIComponent(r) + src) +
        "&rnd=" + Math.random().toString(36).slice(2);
      if (!(navigator.sendBeacon && navigator.sendBeacon(u))) new Image().src = u;
    } catch (e) {}
  }
  window.bbCount = send;
  var q = new URLSearchParams(location.search), keep = [];
  // a shared link can say where it was shared (?ref=telegram): GoatCounter shows it as the source; nothing else in the query is sent
  var tag = q.get("ref") || q.get("utm_source"), src = tag ? "&q=" + encodeURIComponent("?ref=" + tag.slice(0, 40)) : "";
  ["print", "lang"].forEach(function (k) { if (q.get(k)) keep.push(k + "=" + q.get(k)); });
  var app = window.matchMedia && matchMedia("(display-mode: standalone)").matches;
  // one name per page: "/index.html" and "/" are both "/", "/de" and "/de/" both "/de/"
  var path = location.pathname.replace(/index\\.html$/, "");
  if (!/\\/$/.test(path) && !/\\.[a-z]+$/i.test(path)) path += "/";
  send(path + (keep.length ? "?" + keep.join("&") : "") + (app ? " (app)" : ""));
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]"), h = a && a.getAttribute("href");
    if (h && /\\.(zip|pdf)([?#]|$)/i.test(h)) send("download: " + h.split(/[?#]/)[0].split("/").pop(), true);
  });
})();
</script>
<!-- /count -->"""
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
                     ["_numbers.md", "first-48-hours.md"])],
        "pack": "pack.txt", "zip": "berlin-blackout-offline.zip", "manifest": "berlin-blackout-offline-MANIFEST.txt",
        "manifest_head": "Berlin Blackout download for phones, built {date}",
        "switch": "Deutsch", "checked": "Last checked {date}.", "count": "Visits are counted anonymously, without cookies.", "by": "Made by Cian Hamilton and Moritz Pfau.", "more": "More, for the nerdy", "online": "Online at",
    },
    "de": {
        "print_pages": {"januar-2026": "case-study-jan-2026.md"},
        "pdf_names": {"case-study-jan-2026.md": "stromausfall-januar-2026.pdf"},
        "bundles": [("notfallblatt-stromausfall.pdf", "Stromausfall in Berlin: was tun",
                     ["_numbers.md", "first-48-hours.md"])],
        "pack": "pack-de.txt", "zip": "berlin-blackout-offline-de.zip", "manifest": "berlin-blackout-offline-de-MANIFEST.txt",
        "manifest_head": "Berlin Blackout, Download fürs Handy, erstellt am {date}",
        "switch": "English", "checked": "Zuletzt geprüft am {date}.", "count": "Besuche werden anonym gezählt, ohne Cookies.", "by": "Erstellt von Cian Hamilton und Moritz Pfau.", "more": "Mehr für Nerds", "online": "Online unter",
    },
}


# The map app (berlin/): its own document pages, made from the print sheets, and the files its service worker keeps.
APP = ROOT / "berlin"
APP_DOCS = [("numbers", "_numbers.md"), ("first-48-hours", "first-48-hours.md"),
            ("making-water-safe", "making-water-safe.md"), ("january-2026", "case-study-jan-2026.md")]
APP_FIXED = ["berlin_emergency_map.html", "manifest.webmanifest", "manifest-de.webmanifest", "icon-192.png", "icon-512.png",
             "docs/app.css"]
APP_MAP = "berlin_emergency_map.html"
# The PDF of the custom sheet: libraries the map loads when the PDF is made (pinned, versioned file names so an open page
# of an older release never gets a different version under the same name), and pages 2-4 per language, made from the
# app document SHEET_DOC (PRINT_DOCS in the map) with SHEET_CSS.
APP_VENDOR = ["vendor/pdf-lib-1.17.1.min.js", "vendor/html2canvas-1.4.1.min.js"]
SHEET_DOC, SHEET_PDF, SHEET_CSS, SHEET_PAGES = "first-48-hours", "sheet-pages.pdf", "sheet-pages.css", 3
SW_START, SW_END = "// ---- release (written by build.py) ----\n", "// ---- end of release ----\n"
# Short names of the documents, as in the Documents list of the map (its DOCS list must use the same ones).
APP_L10N = {
    "en": {"names": {"numbers": "Emergency numbers and radio", "first-48-hours": "The first 48 hours",
                     "making-water-safe": "Making water safe", "january-2026": "What January 2026 was like"},
           "back": "Back to map", "others": "Other documents", "net": "needs internet"},
    "de": {"names": {"numbers": "Notrufnummern und Radio", "first-48-hours": "Die ersten 48 Stunden",
                     "making-water-safe": "Wasser trinkbar machen", "january-2026": "So war der Januar 2026"},
           "back": "Zurück zur Karte", "others": "Weitere Dokumente", "net": "braucht Internet"},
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
        return f"{max(1, round(n / 1e3))}\u00a0KB"
    return f"{n / 1e6:.1f}\u00a0MB" if n < 10e6 else f"{round(n / 1e6)}\u00a0MB"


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


def page_url(lang, name):
    return SITE_URL + LANGS[lang] + ("" if name == "index" else f"{name}.html")


def share_tags(meta, title, name, lang):
    """Search and link-preview tags: description, canonical address, and the Open Graph image (tools/og_image.py)
    that messengers, nebenan and Facebook show when someone shares a link."""
    e = lambda s: html.escape(s, quote=True)
    desc = meta.get("description", "")
    tags = [f'<link rel="canonical" href="{page_url(lang, name)}">']
    if desc:
        tags.append(f'<meta name="description" content="{e(desc)}">')
    tags += [f'<meta property="og:type" content="website">',
             f'<meta property="og:site_name" content="Berlin Blackout">',
             f'<meta property="og:title" content="{e(title)}">',
             *([f'<meta property="og:description" content="{e(desc)}">'] if desc else []),
             f'<meta property="og:url" content="{page_url(lang, name)}">',
             f'<meta property="og:image" content="{SITE_URL}og-{lang}.png">',
             '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
             f'<meta property="og:locale" content="{"de_DE" if lang == "de" else "en_GB"}">',
             '<meta name="twitter:card" content="summary_large_image">']
    return "\n" + "\n".join(tags)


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
    head_title = meta.get("head_title", meta["title"])   # front matter may give a longer title for search results
    social = "" if offline else share_tags(meta, head_title, name, lang)
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(head_title)}</title>{social}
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
<p>{t["checked"].format(date=checked)} {more}</p>{"" if offline else f'{chr(10)}<p class="count">{t["by"] + " " if name in ("index", "nerds") else ""}{t["count"]}</p>'}
</footer>{"" if offline else chr(10) + COUNT_JS}
</body></html>
"""


def app_files():
    """Every file of the map app's release, relative to berlin/."""
    return (APP_FIXED + APP_VENDOR + [f"docs/{lang}/{name}.html" for lang in LANGS for name, _ in APP_DOCS]
            + [f"docs/{lang}/{SHEET_PDF}" for lang in LANGS])


def sw_block():
    """The release list for berlin/sw.js: a fingerprint of all the files, their total size and each file's SHA-256."""
    files = {f: hashlib.sha256((APP / f).read_bytes()).hexdigest() for f in app_files()}
    release = hashlib.sha256("".join(f"{f} {h}\n" for f, h in files.items()).encode()).hexdigest()[:12]
    size = sum((APP / f).stat().st_size for f in files)
    return (SW_START + f'const RELEASE = "{release}";\nconst BYTES = {size};\nconst FILES = '
            + json.dumps(files, indent=2) + ";\n" + SW_END)


def sw_current():
    text = (APP / "sw.js").read_text(encoding="utf-8")
    a, b = text.find(SW_START), text.find(SW_END)
    assert a >= 0 and b > a, "berlin/sw.js has lost its release markers"
    return text, a, b + len(SW_END)


def app_page(lang, name, md_file, src, checked, text=None):
    """One document page of the map app: plain, with a way back to the map in the same language at top and bottom.
    text: the Markdown to use instead of the file (the sheet editor's unsaved text)."""
    t = APP_L10N[lang]
    if text is None:
        text = (CONTENT / lang / "print" / md_file).read_text(encoding="utf-8")
    if text.startswith("---\n"):
        meta, md = front_matter(text)
    else:   # a part of the print sheet without front matter: its first heading is the title
        m = re.match(r"# (.+?)(?: \{[^}]*\})?\n", text)
        assert m, f"{md_file} needs front matter or a first heading"
        meta, md = {"title": m.group(1)}, text[m.end():]
    md = ("\n" + md).replace("\n# ", "\n## ")
    body = pandoc(fill(md, src, {}))
    # Links out of the app need the internet: say so next to each.
    body = re.sub(r'<a href="(https?://[^"]+)"([^>]*)>(.*?)</a>',
                  rf'<a href="\1" class="ext"\2>\3</a> <span class="net">({t["net"]})</span>', body, flags=re.S)
    back = f'<nav class="back"><a href="../../{APP_MAP}?lang={lang}">← {t["back"]}</a></nav>'
    others = "".join(f'<li><a href="{n}.html">{html.escape(t["names"][n])}</a></li>' for n, _ in APP_DOCS if n != name)
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#d7191c">
<title>{html.escape(meta["title"])}</title>
<link rel="stylesheet" href="../app.css">
<link rel="icon" href="../../icon-192.png">
</head><body>
<!-- Built by build.py from content/{lang}/print/{md_file} for the map app. Edit that file, not this one. -->
{back.replace('class="back"', 'class="back top"')}
<main>
<h1>{html.escape(meta["title"])}</h1>
{body}
</main>
<nav class="others"><h2>{t["others"]}</h2><ul>{others}</ul></nav>
{back}
<footer><p>{L10N[lang]["checked"].format(date=fmt_date(checked, lang))}</p></footer>
</body></html>
"""


def build_app(src):
    """The map app's documents in berlin/docs/, its stylesheet, and the release list in berlin/sw.js."""
    docs = APP / "docs"
    docs.mkdir(exist_ok=True)
    css = (CONTENT / "app.css").read_text(encoding="utf-8")
    (docs / "app.css").write_text("/* Copied by build.py from content/app.css. Edit that file, not this one. */\n" + css,
                                  encoding="utf-8")
    for lang in LANGS:
        checked = front_matter((CONTENT / lang / "index.md").read_text(encoding="utf-8"))[0]["checked"]
        (docs / lang).mkdir(exist_ok=True)
        for name, md_file in APP_DOCS:
            out = docs / lang / f"{name}.html"
            out.write_text(app_page(lang, name, md_file, src, checked), encoding="utf-8")
            print(f"wrote {out.relative_to(ROOT)}")
        build_sheet_pdf(lang)
    m = map_with_count()
    if m != (APP / APP_MAP).read_text(encoding="utf-8"):
        (APP / APP_MAP).write_text(m, encoding="utf-8")
        print(f"wrote berlin/{APP_MAP} (visit counting block)")
    text, a, b = sw_current()
    (APP / "sw.js").write_text(text[:a] + sw_block() + text[b:], encoding="utf-8")
    print(f"wrote berlin/sw.js (release of {len(app_files())} files, {human_size(app_bytes())})")


def sheet_html(lang):
    """The text of pages 2-4 of the sheet PDF: the <main> of the app's SHEET_DOC page, as the print screen uses it."""
    page = (APP / "docs" / lang / f"{SHEET_DOC}.html").read_text(encoding="utf-8")
    main = re.search(r"<main>(.*)</main>", page, re.S).group(1)
    return (f'<!doctype html>\n<html lang="{lang}"><head><meta charset="utf-8"><title>{SHEET_DOC}</title></head>'
            f'<body><main>{main}</main></body></html>\n')


def build_sheet_pdf(lang):
    """berlin/docs/<lang>/sheet-pages.pdf with WeasyPrint (same input, same bytes); stops the build if it is wrong."""
    out = APP / "docs" / lang / SHEET_PDF
    subprocess.run(["weasyprint", "-s", str(CONTENT / SHEET_CSS), "-", str(out)], input=sheet_html(lang).encode(), check=True)
    problems = sheet_pdf_problems(lang)
    assert not problems, "; ".join(problems)
    print(f"wrote {out.relative_to(ROOT)} ({human_size(out.stat().st_size)})")


def words(text):
    import unicodedata
    return sorted(re.findall(r"\w+", unicodedata.normalize("NFKC", text).lower()))


def sheet_pdf_problems(lang):
    """Why berlin/docs/<lang>/sheet-pages.pdf is not right: not SHEET_PAGES A4 pages, text missing, or fonts not embedded."""
    out, name = APP / "docs" / lang / SHEET_PDF, f"berlin/docs/{lang}/{SHEET_PDF}"
    if not out.is_file():
        return [f"{name} is missing: run python3 build.py"]
    bad = []
    if not shutil.which("pdftotext"):   # no poppler (the offline-pack workflow): pages and sizes only, read with Python
        data = out.read_bytes()
        parts = [data]
        for m in re.finditer(rb"stream\r?\n", data):
            try:
                parts.append(zlib.decompressobj().decompress(data[m.end():]))
            except zlib.error:
                pass
        raw = b"\n".join(parts)
        sizes = [b.split()[2:] for b in re.findall(rb"/MediaBox\s*\[([^\]]*)\]", raw)]
        if len(re.findall(rb"/Type\s*/Page(?![A-Za-z])", raw)) != SHEET_PAGES or len(sizes) != SHEET_PAGES:
            bad.append(f"{name} does not have {SHEET_PAGES} pages: make the type smaller in content/{SHEET_CSS}")
        if any(abs(float(w) - 595.3) > 1 or abs(float(h) - 841.9) > 1 for w, h in sizes):
            bad.append(f"{name} has a page that is not A4")
        print(f"(no poppler: {name} checked for pages and size only, not its text)")
        return bad
    info = subprocess.run(["pdfinfo", "-f", "1", "-l", "99", str(out)], capture_output=True, text=True, check=True).stdout
    sizes = re.findall(r"^Page\s+\d+ size:\s+([\d.]+) x ([\d.]+)", info, re.M)
    if len(sizes) != SHEET_PAGES:
        bad.append(f"{name} has {len(sizes)} pages, not {SHEET_PAGES}: make the type smaller in content/{SHEET_CSS}")
    if any(abs(float(w) - 595.3) > 1 or abs(float(h) - 841.9) > 1 for w, h in sizes):
        bad.append(f"{name} has a page that is not A4")
    text = subprocess.run(["pdftotext", "-layout", str(out), "-"], capture_output=True, text=True, check=True).stdout
    main = re.sub(r'<span class="net">.*?</span>', "", re.search(r"<main>(.*)</main>", sheet_html(lang), re.S).group(1), flags=re.S)
    # numbered lists print their numbers
    main = re.sub(r"<ol[^>]*>.*?</ol>", lambda m: re.sub(r"<li>", lambda _, n=iter(range(1, 999)): f"<li>{next(n)}. ", m.group(0)), main, flags=re.S)
    if words(text) != words(html.unescape(re.sub(r"<[^>]+>", " ", main))):
        bad.append(f"{name} does not have the whole text of docs/{lang}/{SHEET_DOC}.html: run python3 build.py")
    fonts = subprocess.run(["pdffonts", str(out)], capture_output=True, text=True, check=True).stdout.splitlines()[2:]
    if not fonts or any(line.split()[-5] != "yes" for line in fonts):
        bad.append(f"{name} has a font that is not embedded")
    return bad


def map_with_count():
    """The map's text with the current COUNT_JS between its markers (added before </body> the first time)."""
    text = (APP / APP_MAP).read_text(encoding="utf-8")
    a = text.find("<!-- count:")
    if a < 0:
        b = text.rindex("</body>")
        return text[:b] + COUNT_JS + "\n" + text[b:]
    b = text.index("<!-- /count -->", a) + len("<!-- /count -->")
    return text[:a] + COUNT_JS + text[b:]


def app_bytes():
    return sum((APP / f).stat().st_size for f in app_files())


def build():
    src = sources()
    build_app(src)
    for lang, outdir in LANGS.items():
        prefix = "../" * outdir.count("/")
        files = pack_files(lang)
        stats = {"zip_url": zip_url(lang), "zip_size": human_size(zip_bytes([f for f in files if (ROOT / f[0]).is_file()])),
                 "app_size": human_size(app_bytes())}
        if lang == "de":  # German decimal comma: 9,5 MB
            stats = {k: (v.replace(".", ",") if k.endswith("_size") else v) for k, v in stats.items()}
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
    write_sitemap()


def write_sitemap():
    """sitemap.xml and robots.txt for search engines: every site page in both languages, plus the map."""
    urls = [page_url(lang, name) for lang in LANGS for name, _ in site_pages(lang)]
    urls.append(SITE_URL + "berlin/berlin_emergency_map.html")
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    print("wrote sitemap.xml, robots.txt")


BUNDLE_ONLY = {"first-48-hours.md", "making-water-safe.md"}   # shipped only inside the bundle, not as their own PDFs
PAGE_BREAK = '\n\n<div style="page-break-before: always"></div>\n\n'


def run_pandoc_pdf(md_text, out, lang="en", extra_css=None):
    css = ["--css", str(CONTENT / "print.css")] + (["--css", str(CONTENT / extra_css)] if extra_css else [])
    subprocess.run(["pandoc", "-f", "markdown-smart", "--pdf-engine=weasyprint", "--standalone", "-M", f"lang={lang}",
                    *css, "-o", str(out)], input=md_text, text=True, check=True)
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
            run_pandoc_pdf(md, ROOT / "downloads" / name, lang, extra_css="print-sheet.css")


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
    check_app(bad)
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


def check_app(bad):
    """The map app: every file of the release exists, its pages link only to files it keeps (or, marked, to the
    internet), the map lists every document, and sw.js lists the files as they are now."""
    files = app_files()
    missing = [f for f in files if not (APP / f).is_file()]
    bad += [f"berlin/{f} is in the app's release but missing" for f in missing]
    if missing:
        return
    kept = {(APP / f).resolve() for f in files}
    built = {p.relative_to(APP).as_posix() for p in (APP / "docs").rglob("*.html")}
    bad += [f"berlin/{f} is not a document of the app (APP_DOCS); delete it" for f in sorted(built - set(files))]
    for f in [f for f in files if f.endswith(".html") and f != APP_MAP]:
        page = APP / f
        text = page.read_text(encoding="utf-8")
        for href in re.findall(r'(?:href|src)="([^"]+)"', text):
            href = html.unescape(href)
            if is_local(href) and not href.startswith("#"):
                if (page.parent / re.split(r"[?#]", href)[0]).resolve() not in kept:
                    bad.append(f"berlin/{f}: {href} is not kept offline by the app")
        lang = f.split("/")[1]
        if text.count('class="ext"') != text.count(f'({APP_L10N[lang]["net"]})') or re.search(r'<a href="https?:(?![^>]*class="ext")', text):
            bad.append(f"berlin/{f}: a link to the internet is not marked as needing it")
    map_text = (APP / APP_MAP).read_text(encoding="utf-8")
    for lang in LANGS:
        for name, _ in APP_DOCS:
            entry = f'["docs/{lang}/{name}.html", {json.dumps(APP_L10N[lang]["names"][name], ensure_ascii=False)}]'
            if entry not in map_text:
                bad.append(f"the map's DOCS list lacks {entry}")
    for m in ["manifest.webmanifest", "manifest-de.webmanifest"]:
        start = json.loads((APP / m).read_text(encoding="utf-8"))["start_url"]
        if (APP / start.split("?")[0]).resolve() not in kept:
            bad.append(f"berlin/{m}: start_url {start} is not kept offline")
    if map_with_count() != (APP / APP_MAP).read_text(encoding="utf-8"):
        bad.append(f"berlin/{APP_MAP} has an older visit counting block: run python3 build.py")
    for lang in LANGS:
        bad += sheet_pdf_problems(lang)
    rights = (ROOT / "downloads/RIGHTS.md").read_text(encoding="utf-8")
    licences = (APP / "vendor/LICENSES.txt").read_text(encoding="utf-8") if (APP / "vendor/LICENSES.txt").is_file() else ""
    vendored = sorted(p.relative_to(APP).as_posix() for p in (APP / "vendor").iterdir() if p.name != "LICENSES.txt")
    for f in vendored:
        if f not in APP_VENDOR:
            bad.append(f"berlin/{f} is not in APP_VENDOR (the app's release); delete it or add it")
        if f"`{Path(f).name}`" not in rights or Path(f).name not in licences:
            bad.append(f"berlin/{f} needs an entry in downloads/RIGHTS.md and its licence in berlin/vendor/LICENSES.txt")
        if Path(f).name not in map_text:
            bad.append(f"berlin/{f} is not loaded by the map (its file name is not in {APP_MAP})")
    text, a, b = sw_current()
    if text[a:b] != sw_block():
        bad.append("berlin/sw.js lists an older release: run python3 build.py")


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
