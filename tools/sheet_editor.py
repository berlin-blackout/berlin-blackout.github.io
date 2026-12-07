"""Local editor for the printed emergency sheet (pages 2-4 of the custom print, and the "Print without a map" PDF).

    python3 tools/sheet_editor.py            # then open http://127.0.0.1:8096/

Left: the Markdown of the three print parts (numbers and radio, the first 48 hours, making water safe), English or
German. Right: a live preview made with the same pandoc call and print.css as the real build, or the real PDF.
"Save" writes the file in content/<lang>/print/. "Make PDF" builds the bundle PDF the way build.py pdfs does and shows it
with its page count. Nothing is committed or pushed; run python3 build.py && python3 build.py pdfs before publishing.
Page 1 of the custom print (the map of your area) is drawn by the map itself and is not edited here.
"""
import json
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

PARTS = ["_numbers.md", "first-48-hours.md", "making-water-safe.md"]
LABELS = {"_numbers.md": "Numbers and radio", "first-48-hours.md": "The first 48 hours", "making-water-safe.md": "Making water safe"}
PORT = 8096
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
    css = (build.CONTENT / "print.css").read_text(encoding="utf-8")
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
                    "--css", str(build.CONTENT / "print.css"), "-o", str(out)], input=md, text=True, check=True,
                   capture_output=True)
    return out, build.pdf_pages(out)


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Emergency sheet editor</title>
<style>
body{margin:0;font:14px system-ui,sans-serif;display:flex;height:100vh}
#l{width:46%;display:flex;flex-direction:column;border-right:1px solid #ccc}
#bar{padding:8px;display:flex;gap:6px;align-items:center;flex-wrap:wrap;border-bottom:1px solid #ccc;background:#f6f6f6}
#tabs button,#bar button{padding:6px 10px;border:1px solid #bbb;background:#fff;border-radius:6px;cursor:pointer}
#tabs button.on{background:#222;color:#fff;border-color:#222}
textarea{flex:1;border:0;padding:12px;font:13px/1.5 ui-monospace,Menlo,monospace;resize:none;outline:none}
#r{flex:1;display:flex;flex-direction:column}
#rbar{padding:8px;border-bottom:1px solid #ccc;background:#f6f6f6;display:flex;gap:6px;align-items:center}
iframe{flex:1;border:0;background:#888}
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
  <div id="rbar"><button id="vp">Live preview</button><button id="vpdf">Make PDF</button><span id="msg">Pages 2-4 of the custom print. Page 1, the map of your area, is made by the map.</span></div>
  <iframe id="fr"></iframe>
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
  pick(cur); preview();
}
function pick(p) { cur = p; $("ed").value = texts[p]; $("tabs").querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.p === p)); state(); }
function state() { const d = PARTS.filter(p => texts[p] !== saved[p]); $("state").innerHTML = d.length ? `<span class="dirty">Unsaved: ${d.map(p => LABELS[p]).join(", ")}</span>` : "All saved"; }
$("ed").oninput = () => { texts[cur] = $("ed").value; state(); clearTimeout(t); t = setTimeout(preview, 500); };
async function preview() {
  const r = await fetch("/api/preview", {method: "POST", body: JSON.stringify({lang, texts})});
  $("fr").srcdoc = await r.text(); $("msg").textContent = "Live preview (approximate page breaks). Use Make PDF to check the real page count.";
}
$("vp").onclick = preview;
$("vpdf").onclick = async () => {
  $("msg").textContent = "Making the PDF…";
  const r = await fetch("/api/pdf", {method: "POST", body: JSON.stringify({lang, texts})}); const j = await r.json();
  if (j.error) { $("msg").textContent = "Error: " + j.error; return; }
  $("fr").removeAttribute("srcdoc"); $("fr").src = "/pdf/" + j.file + "?t=" + Date.now();
  $("msg").innerHTML = `Real PDF: <b>${j.pages} pages</b>` + (j.pages > 3 ? ' <span class="dirty">(the sheet is meant to be 3 pages)</span>' : "");
};
$("save").onclick = async () => {
  for (const p of PARTS) if (texts[p] !== saved[p]) {
    const r = await fetch("/api/save", {method: "POST", body: JSON.stringify({lang, name: p, text: texts[p]})});
    if (r.ok) saved[p] = texts[p];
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
            if self.path == "/api/pdf":
                out, pages = make_pdf(lang, texts)
                return self._send(200, json.dumps({"file": out.name, "pages": pages}), "application/json")
            if self.path == "/api/save":
                name = j.get("name")
                if name not in PARTS:
                    return self._send(400, "bad name")
                (build.CONTENT / lang / "print" / name).write_text(j.get("text", ""), encoding="utf-8")
                return self._send(200, "ok")
        except subprocess.CalledProcessError as e:
            return self._send(200, json.dumps({"error": (e.stderr or str(e))[-500:]}), "application/json")
        except Exception as e:
            return self._send(200, json.dumps({"error": str(e)[-500:]}), "application/json")
        self._send(404, "not found")


if __name__ == "__main__":
    print(f"Emergency sheet editor: http://127.0.0.1:{PORT}/  (editing {build.CONTENT})")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
