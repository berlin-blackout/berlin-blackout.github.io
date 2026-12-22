"""Makes the link-preview images og-en.png and og-de.png (1200 x 630) at the site root.

    python3 tools/og_image.py      # needs WeasyPrint and pdftoppm (poppler)

Messengers, nebenan, Facebook and search engines show this image when someone shares a link to the site
(build.py points the og:image tag at it). The example maps in tools/og/ are crops of the 14163 Zehlendorf sheet.
"""
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "tools" / "og"
TEXT = {
    "de": ("Stromausfall in Berlin:<br>Bist du vorbereitet?",
           "Kostenloses Notfallblatt mit einer Karte deiner Gegend",
           ["Nächste Straßenbrunnen und <span style=\"white-space:nowrap\">Kat-Leuchttürme</span>", "Tipps für Tage ohne Strom", "Karte funktioniert auch offline"],
           "berlinblackout.com/de", "Karte © OpenStreetMap-Mitwirkende"),
    "en": ("Power cut in Berlin:<br>Are you prepared?",
           "A free emergency sheet with a map of your area",
           ["Nearest street pumps and emergency centres", "Tips for days without power", "The map works offline too"],
           "berlinblackout.com", "Map © OpenStreetMap contributors"),
}


def page(lang):
    title, sub, points, url, credit = TEXT[lang]
    items = "".join(f"<li>{p}</li>" for p in points)
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><style>
@page {{ size: 1200px 630px; margin: 0; }}
* {{ box-sizing: border-box; }} html, body {{ margin: 0; }}
body {{ width: 1200px; height: 630px; font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; color: #151515; background: #fff; position: relative; overflow: hidden; }}
.top {{ background: #b3261e; color: #fff; height: 190px; padding: 0 48px; display: flex; align-items: center; gap: 30px; }}
.top img {{ width: 112px; height: 112px; }}
.top h1 {{ font-size: 58px; line-height: 1.05; margin: 0; font-weight: 800; letter-spacing: -0.5px; }}
.left {{ position: absolute; left: 48px; top: 222px; width: 520px; }}
.left h2 {{ font-size: 36px; line-height: 1.15; margin: 0 0 22px; }}
.left ul {{ margin: 0; padding-left: 26px; font-size: 25px; line-height: 1.45; }}
.url {{ position: absolute; left: 48px; bottom: 34px; font-size: 32px; font-weight: 800; color: #b3261e; }}
.map {{ position: absolute; right: 40px; top: 222px; width: 560px; }}
.map img {{ width: 560px; border: 2px solid #999; display: block; }}
.credit {{ font-size: 13px; color: #666; margin-top: 4px; text-align: right; }}
</style></head><body>
<div class="top"><img src="{ROOT / 'favicon.svg'}"><h1>{title}</h1></div>
<div class="left"><h2>{sub}</h2><ul>{items}</ul></div>
<div class="url">{url}</div>
<div class="map"><img src="{HERE / f'map-{lang}.png'}"><div class="credit">{credit}</div></div>
</body></html>"""


def main():
    with tempfile.TemporaryDirectory() as tmp:
        for lang in TEXT:
            src, pdf = Path(tmp) / f"{lang}.html", Path(tmp) / f"{lang}.pdf"
            src.write_text(page(lang), encoding="utf-8")
            subprocess.run(["weasyprint", str(src), str(pdf)], check=True, capture_output=True)
            out = ROOT / f"og-{lang}"
            subprocess.run(["pdftoppm", "-r", "96", "-png", "-singlefile", str(pdf), str(out)], check=True)
            print(f"wrote {out.name}.png")


if __name__ == "__main__":
    main()
