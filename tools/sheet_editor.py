"""Local editor for the printed emergency sheet (pages 2-4 of the custom print, and the "Print without a map" PDF).

    python3 tools/sheet_editor.py            # then open http://127.0.0.1:8096/

Left: the Markdown of the three print parts (numbers and radio, the first 48 hours, making water safe), English or
German. Right: a live preview made with the same pandoc call and print.css as the real build, or the real PDF.
"Save" writes the file in content/<lang>/print/. "Make PDF" builds the bundle PDF the way build.py pdfs does and shows it
with its page count. Nothing is committed or pushed; run python3 build.py && python3 build.py pdfs before publishing.
Page 1 of the custom print (the map of your area) is drawn by the map itself and is not edited here.
"""
import json
import os
import subprocess
import threading
import sys
import tempfile
from functools import partial
from http.server import BaseHTTPRequestHandler, SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

PARTS = [p for p in build.L10N["en"]["bundles"][0][2] if p != "|"]   # the parts of the printed sheet
LABELS = {"_numbers.md": "Numbers and radio", "first-48-hours.md": "What to do in a blackout"}
LABELS = {p: LABELS.get(p, p) for p in PARTS}
SHEET_CSS = ["print.css", "print-sheet.css"]   # the same stylesheets as the bundle in build.pdfs()
PORT = 8096
SITE_PORT = 8097   # the site, served for the "with map" printout, with the sheet text taken from the editor
PUPPETEER = os.environ.get("PUPPETEER_NODE_MODULES",
                           "/private/tmp/claude-501/-Users-cian-Documents-Prepping/4bfa9b15-90f2-4671-94c0-7f88fb59594f/scratchpad/pt/node_modules")
LIVE = {}   # lang -> {part: text}: what the editor last asked to print, served in place of the saved files
OUT = Path(tempfile.gettempdir()) / "sheet-editor"
OUT.mkdir(exist_ok=True)


def bundle_md(lang, texts):
    """The same assembly as build.pdfs() for the bundle, from the given texts."""
    name, title, parts = build.L10N[lang]["bundles"][0]
    bodies = []
    for part in parts:
        if part == "|":
            bodies.append(build.PAGE_BREAK)
            continue
        text = texts.get(part)
        if text is None:
            text = (build.CONTENT / lang / "print" / part).read_text(encoding="utf-8")
        if text.startswith("---\n"):
            meta, text = build.front_matter(text)
            text = f"# {meta['title']} {{.sheet}}\n\n" + text.replace("\n# ", "\n## ")
        bodies.append(text)
    return name, f'---\ntitle: "{title}"\n---\n\n' + "\n\n".join(bodies)


def preview_html(lang, texts):
    _, md = bundle_md(lang, texts)
    body = subprocess.run(["pandoc", "-f", "markdown-smart", "--standalone", "-M", f"lang={lang}", "-t", "html"],
                          input=md, text=True, capture_output=True, check=True).stdout
    css = "\n".join((build.CONTENT / c).read_text(encoding="utf-8") for c in SHEET_CSS)
    # show A4 pages on screen: page-break divs become visible gaps
    screen = """
    <style>
    html{background:#888} body{background:#fff;width:210mm;margin:12px auto;padding:11mm 13mm;box-sizing:border-box;
      box-shadow:0 2px 10px rgba(0,0,0,.4)}
    div[style*="page-break-before"]{border-top:10px solid #888;margin:6mm -13mm;}
    </style>"""
    return body.replace("</head>", f"<style>{css}</style>{screen}</head>")


def make_pdf(lang, texts):
    name, md = bundle_md(lang, texts)
    out = OUT / f"{lang}-{name}"
    subprocess.run(["pandoc", "-f", "markdown-smart", "--pdf-engine=weasyprint", "--standalone", "-M", f"lang={lang}",
                    *[a for c in SHEET_CSS for a in ("--css", str(build.CONTENT / c))], "-o", str(out)], input=md, text=True, check=True,
                   capture_output=True)
    return out, build.pdf_pages(out), page_images(out, f"{lang}-page")


def page_images(pdf, stem):
    for old in OUT.glob(f"{stem}-*.png"):
        old.unlink()
    subprocess.run(["pdftoppm", "-r", "120", "-png", str(pdf), str(OUT / stem)], check=True, capture_output=True)
    return [f.name for f in sorted(OUT.glob(f"{stem}-*.png"), key=lambda f: int(f.stem.rsplit("-", 1)[1]))]


def make_map_pdf(lang, texts, postcode):
    """The custom print (area map + sheet) as the website makes it, in headless Chrome, with the editor's text."""
    LIVE[lang] = dict(texts)
    out = OUT / f"{lang}-with-map.pdf"
    subprocess.run(["node", str(ROOT / "tools" / "print_with_map.js"), f"http://127.0.0.1:{SITE_PORT}", str(out), postcode, lang],
                   check=True, capture_output=True, text=True, timeout=120, env={**os.environ, "NODE_PATH": PUPPETEER})
    return out, build.pdf_pages(out), page_images(out, f"{lang}-map")


class Site(SimpleHTTPRequestHandler):
    """The site from ROOT, except the map app's sheet pages, made from the editor's text."""
    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path.split("?")[0]
        for lang in build.LANGS:
            for name, md_file in build.APP_DOCS:
                if path == f"/berlin/docs/{lang}/{name}.html" and md_file in LIVE.get(lang, {}):
                    checked = build.front_matter((build.CONTENT / lang / "index.md").read_text(encoding="utf-8"))[0]["checked"]
                    body = build.app_page(lang, name, md_file, build.sources(), checked, LIVE[lang][md_file]).encode("utf-8")
                    self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store")
                    self.end_headers(); self.wfile.write(body)
                    return
        return super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Emergency sheet editor</title>
<style>
body{margin:0;font:14px system-ui,sans-serif;display:flex;height:100vh}
#l{width:46%;display:flex;flex-direction:column;border-right:1px solid #ccc}
#bar{padding:8px;display:flex;gap:6px;align-items:center;flex-wrap:wrap;border-bottom:1px solid #ccc;background:#f6f6f6}
#tabs button,#bar button{padding:6px 10px;border:1px solid #bbb;background:#fff;border-radius:6px;cursor:pointer}
#tabs button.on,#modes button.on{background:#222;color:#fff;border-color:#222}
#modes button{padding:6px 10px;border:1px solid #bbb;background:#fff;border-radius:6px;cursor:pointer}
textarea{flex:1;border:0;padding:12px;font:13px/1.5 ui-monospace,Menlo,monospace;resize:none;outline:none}
#r{flex:1;display:flex;flex-direction:column}
#rbar{padding:8px;border-bottom:1px solid #ccc;background:#f6f6f6;display:flex;gap:6px;align-items:center}
#pv{flex:1;overflow:auto;background:#777;padding:14px;display:flex;flex-wrap:wrap;gap:14px;justify-content:center;align-content:flex-start}
#pv img{width:min(100%,640px);box-shadow:0 2px 10px rgba(0,0,0,.45);background:#fff}
#pv.busy{opacity:.6}
#rbar a{color:#0645ad}
#msg{color:#555;margin-left:auto}
.dirty{color:#b3261e;font-weight:600}
</style></head><body>
<div id="l">
  <div id="bar">
    <select id="lang"><option value="en">English</option><option value="de">Deutsch</option></select>
    <span id="tabs"></span>
    <button id="save">Save</button><span id="state"></span>
  </div>
  <textarea id="ed" spellcheck="true"></textarea>
</div>
<div id="r">
  <div id="rbar"><span id="modes"><button data-m="sheet" class="on">Without map (4 pages)</button><button data-m="map">With map</button></span>
    <input id="plzv" value="10969" size="5" maxlength="5" title="Postcode for the map page" hidden><button id="vpdf">Refresh</button><a id="open" href="#" target="_blank">Open the PDF</a><span id="msg">Making the PDF…</span></div>
  <div id="pv"></div>
</div>
<script>
const PARTS = %PARTS%, LABELS = %LABELS%;
let lang = "en", cur = PARTS[1], texts = {}, saved = {}, t = null;
const $ = id => document.getElementById(id);
async function load() {
  const r = await fetch("/api/files?lang=" + lang); const j = await r.json();
  texts = j; saved = Object.assign({}, j);
  $("tabs").innerHTML = PARTS.map(p => `<button data-p="${p}">${LABELS[p]}</button>`).join(" ");
  $("tabs").querySelectorAll("button").forEach(b => b.onclick = () => pick(b.dataset.p));
  pick(cur); render();
}
function pick(p) { cur = p; $("ed").value = texts[p]; $("tabs").querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.p === p)); state(); }
function state() { const d = PARTS.filter(p => texts[p] !== saved[p]); $("state").innerHTML = d.length ? `<span class="dirty">Unsaved: ${d.map(p => LABELS[p]).join(", ")}</span>` : "All saved"; }
$("ed").oninput = () => { texts[cur] = $("ed").value; state(); clearTimeout(t); t = setTimeout(render, 1200); };
// the right side always shows the real PDF, as page images; scrolling stays where it was
let busy = false, again = false, mode = "sheet";
document.querySelectorAll("#modes button").forEach(b => b.onclick = () => {
  mode = b.dataset.m; document.querySelectorAll("#modes button").forEach(x => x.classList.toggle("on", x === b));
  $("plzv").hidden = mode !== "map"; $("pv").replaceChildren(); render();
});
$("plzv").onchange = render;
async function render() {
  if (busy) { again = true; return; }
  busy = true; $("pv").classList.add("busy");
  $("msg").textContent = mode === "map" ? "Making the printout with the map (about 10 s)…" : "Updating…";
  try {
    const r = await fetch(mode === "map" ? "/api/mappdf" : "/api/pdf", {method: "POST", body: JSON.stringify({lang, texts, postcode: $("plzv").value})});
    const j = await r.json();
    if (j.error) { $("msg").textContent = "Error: " + j.error; return; }
    const v = Date.now(), pv = $("pv"), top = pv.scrollTop;
    const imgs = j.pngs.map(n => Object.assign(new Image(), {src: "/png/" + n + "?v=" + v, alt: n}));
    await Promise.all(imgs.map(i => i.decode().catch(() => {})));
    pv.replaceChildren(...imgs); pv.scrollTop = top;
    $("open").href = "/pdf/" + j.file + "?v=" + v;
    $("msg").innerHTML = (mode === "map" ? "With map: " : "") + `<b>${j.pages} pages</b>` + (j.pages > 4 ? ' <span class="dirty">(meant to be 4: cut something)</span>' : "");
  } finally {
    busy = false; $("pv").classList.remove("busy");
    if (again) { again = false; render(); }
  }
}
$("vpdf").onclick = render;
$("save").onclick = async () => {
  for (const p of PARTS) if (texts[p] !== saved[p]) {
    const r = await fetch("/api/save", {method: "POST", body: JSON.stringify({lang, name: p, text: texts[p], base: saved[p]})});
    if (r.ok) saved[p] = texts[p];
    else if (r.status === 409) alert(`"${LABELS[p]}" was changed outside this page since you opened it, so it was not saved. Copy your edits, reload the page, and make them again.`);
  }
  state();
};
$("lang").onchange = () => { if (PARTS.some(p => texts[p] !== saved[p]) && !confirm("Discard unsaved changes?")) { $("lang").value = lang; return; } lang = $("lang").value; load(); };
window.onbeforeunload = () => PARTS.some(p => texts[p] !== saved[p]) ? "unsaved" : undefined;
load();
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(data)))
        self.end_headers(); self.wfile.write(data)

    def log_message(self, *a):
        pass

    def _lang(self, v):
        return v if v in build.LANGS else "en"

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            return self._send(200, PAGE.replace("%PARTS%", json.dumps(PARTS)).replace("%LABELS%", json.dumps(LABELS)))
        if self.path.startswith("/api/files"):
            lang = self._lang(self.path.split("lang=")[-1][:2])
            files = {p: (build.CONTENT / lang / "print" / p).read_text(encoding="utf-8") for p in PARTS}
            return self._send(200, json.dumps(files), "application/json")
        if self.path.startswith("/png/"):
            f = OUT / Path(self.path.split("?")[0][5:]).name
            if f.exists():
                return self._send(200, f.read_bytes(), "image/png")
        if self.path.startswith("/pdf/"):
            name = Path(self.path.split("?")[0][5:]).name
            f = OUT / name
            if f.exists():
                return self._send(200, f.read_bytes(), "application/pdf")
        self._send(404, "not found")

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); j = json.loads(self.rfile.read(n) or b"{}")
        lang = self._lang(j.get("lang", "en")); texts = {k: v for k, v in (j.get("texts") or {}).items() if k in PARTS}
        try:
            if self.path == "/api/preview":
                return self._send(200, preview_html(lang, texts))
            if self.path == "/api/mappdf":
                full = {p: (build.CONTENT / lang / "print" / p).read_text(encoding="utf-8") for p in PARTS}
                full.update(texts)
                out, pages, pngs = make_map_pdf(lang, full, str(j.get("postcode") or "10969")[:5])
                return self._send(200, json.dumps({"file": out.name, "pages": pages, "pngs": pngs}), "application/json")
            if self.path == "/api/pdf":
                out, pages, pngs = make_pdf(lang, texts)
                return self._send(200, json.dumps({"file": out.name, "pages": pages, "pngs": pngs}), "application/json")
            if self.path == "/api/save":
                name = j.get("name")
                if name not in PARTS:
                    return self._send(400, "bad name")
                f = build.CONTENT / lang / "print" / name
                # refuse to overwrite text changed since this page loaded it (another tab, or an edit outside)
                if j.get("base") != f.read_text(encoding="utf-8"):
                    # keep the refused text, so nothing typed is lost; merge it by hand
                    keep = OUT / f"refused-{lang}-{name}"
                    keep.write_text(j.get("text", ""), encoding="utf-8")
                    print(f"refused a save over newer text; kept it in {keep}", flush=True)
                    return self._send(409, "changed")
                f.write_text(j.get("text", ""), encoding="utf-8")
                return self._send(200, "ok")
        except subprocess.CalledProcessError as e:
            err = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or str(e))
            return self._send(200, json.dumps({"error": err[-500:]}), "application/json")
        except Exception as e:
            return self._send(200, json.dumps({"error": str(e)[-500:]}), "application/json")
        self._send(404, "not found")


if __name__ == "__main__":
    site = ThreadingHTTPServer(("127.0.0.1", SITE_PORT), partial(Site, directory=str(ROOT)))
    threading.Thread(target=site.serve_forever, daemon=True).start()
    print(f"Emergency sheet editor: http://127.0.0.1:{PORT}/  (editing {build.CONTENT})")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
