"""Export all German text of the site into one Markdown file for editing, and import it back.

  python3 tools/german_text.py export OUT.md [ENGLISH_REF.md]
  python3 tools/german_text.py import EDITED.md      (then: python3 build.py && python3 build.py pdfs && python3 build.py check)

Sections are delimited by marker lines; the import refuses a file whose markers are missing or changed.
"""
import re, sys, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["content/de/index.md", "content/de/nerds.md", "content/de/print/_numbers.md",
         "content/de/print/first-48-hours.md", "content/de/print/making-water-safe.md",
         "content/de/print/case-study-jan-2026.md"]
MAP = ROOT / "content/berlin_emergency_map.html"
PAIR = re.compile(r'"((?:[^"\\]|\\.)*)"\s*:\s*"((?:[^"\\]|\\.)*)"')
BEGIN = "<!-- ===== FILE: {} ===== -->"
MAPMARK = "<!-- ===== MAP LABELS (one per line: English => German; change only the German side) ===== -->"
END = "<!-- ===== END ===== -->"

HEADER = """# German text of berlin-blackout.github.io, for editing

Who reads it: ordinary people in Berlin who think prepping is a bit odd; a friend sends them the link. Make the German sound natural, plain and friendly, as a Berliner would write it. Use "du". Short sentences. No em dashes.

Rules, so the text can be put back into the site automatically:
- Keep every marker line (`<!-- ===== ... ===== -->`) exactly as it is, and keep the sections in order.
- Keep all formatting and code as it is: `{{...}}` placeholders, `{.big}`, `{#...}`, `::: level` and `:::`, HTML tags like `<p class="...">`, link targets in `(...)`, the `---` blocks at the top of each file (you may change the text after `title:`).
- Keep every fact the same: numbers, prices, phone numbers, dates, distances, percentages.
- The printed emergency sheet (the files `_numbers.md`, `first-48-hours.md`, `making-water-safe.md`) must stay as long as now or shorter; it has to fit on 3 printed pages.
- MeshCore must stay described as sending short text messages only, not voice.
- Map labels: one per line as `English => German`; change only the part after `=>`, keep them short (they are buttons and labels on a phone screen).

"""

def map_pairs():
    t = MAP.read_text(encoding="utf-8")
    s = t.index("const T = {"); e = t.index("\n};", s)
    return t, s, e, PAIR.findall(t[s:e])

def export(out, ref=None):
    parts = [HEADER]
    for f in FILES:
        parts += [BEGIN.format(f), (ROOT / f).read_text(encoding="utf-8").rstrip("\n"), ""]
    _, _, _, pairs = map_pairs()
    parts += [MAPMARK] + [f"{json.loads('\"%s\"' % k)} => {json.loads('\"%s\"' % v)}" for k, v in pairs] + ["", END, ""]
    Path(out).write_text("\n".join(parts), encoding="utf-8")
    print(f"wrote {out}: {len(FILES)} files, {len(pairs)} map labels")
    if ref:
        r = ["# English original of the same text (reference only; do not edit)\n"]
        for f in FILES:
            en = f.replace("content/de/", "content/en/")
            r += [f"<!-- ===== {en} ===== -->", (ROOT / en).read_text(encoding="utf-8").rstrip("\n"), ""]
        Path(ref).write_text("\n".join(r), encoding="utf-8")
        print(f"wrote {ref}")

def do_import(src):
    t = Path(src).read_text(encoding="utf-8")
    pos = []
    for f in FILES:
        m = BEGIN.format(f); i = t.find(m)
        if i < 0: sys.exit(f"marker missing: {m}")
        pos.append((f, i + len(m)))
    mi = t.find(MAPMARK); ei = t.find(END)
    if mi < 0 or ei < 0: sys.exit("map or end marker missing")
    bounds = [p for _, p in pos] + [mi]
    for k, (f, start) in enumerate(pos):
        nxt = t.find("<!-- ===== FILE:", start); stop = nxt if 0 <= nxt < mi else mi
        body = t[start:stop].strip("\n") + "\n"
        (ROOT / f).write_text(body, encoding="utf-8"); print("updated", f)
    lines = [l for l in t[mi + len(MAPMARK):ei].splitlines() if "=>" in l]
    new = {}
    for l in lines:
        en, de = l.split("=>", 1); new[en.strip()] = de.strip()
    html, s, e, pairs = map_pairs()
    block = html[s:e]; changed = 0
    for k, v in pairs:
        en = json.loads('"%s"' % k)
        if en.strip() in new and new[en.strip()] != json.loads('"%s"' % v).strip():
            lead = " " if json.loads('"%s"' % v).startswith(" ") else ""
            nv = json.dumps(lead + new[en.strip()], ensure_ascii=False)[1:-1]
            block = block.replace(f'"{k}": "{v}"', f'"{k}": "{nv}"', 1); changed += 1
    MAP.write_text(html[:s] + block + html[e:], encoding="utf-8")
    print(f"map labels changed: {changed}")

if __name__ == "__main__":
    if sys.argv[1] == "export": export(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif sys.argv[1] == "import": do_import(sys.argv[2])
    else: sys.exit(__doc__)
