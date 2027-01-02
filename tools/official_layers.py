"""Fire stations, police stations and cool rooms in the map from the State of Berlin's open data (daten.berlin.de).

    python3 tools/official_layers.py fetch   # download the WFS layers to tools/official/*.geojson (dated snapshot)
    python3 tools/official_layers.py apply   # replace the map's fire_station, police and cool_room points with them
    python3 tools/official_layers.py check   # show what apply would change, without writing

Sources (both dl-de/zero-2.0, https://www.govdata.de/dl-de/zero-2-0):
- Berliner Feuerwehr, "Feuerwehr Standorte und Einsatzbereiche", layer a_feuerwehr_standorte
  https://daten.berlin.de/datensaetze/feuerwehr-standorte-und-einsatzbereiche-wfs-31d45ce7
- Polizei Berlin, "Polizeidirektionen und Polizeiabschnitte", layer a_polizei_wachen
  https://daten.berlin.de/datensaetze/polizeidirektionen-und-polizeiabschnitte-wfs-1cc4e86e
- "Kühle Räume (Hitzeschutz)", layer kuehle_raeume: public cool rooms for summer heat. A map layer only
  (off by default), never on the printed sheet: they open only in the heat season.
  https://daten.berlin.de/datensaetze/kuhle-raume-hitzeschutz-wfs-89e7079b

Which places go in: the sheet sends people to the nearest fire station and police station when 112 and 110
don't work, so only places that are staffed around the clock and take walk-ins:
- fire: the professional fire stations (station type starting with "FW"). Volunteer-only stations (FF/JF) are
  empty until the volunteers are called in, so they are a separate layer (volunteer_fire, off by default); ambulance stations (RW) and helicopter bases (RTH) are not places to
  walk up to. Any station type not listed below stops the script, so a new code gets a human decision.
- police: every police section station (all are open 24/7 in the data).
Also drops two hospital-internal pharmacies from the OpenStreetMap pharmacy list (not open to the public).
Other kinds in the map stay exactly as they are. Then run python3 build.py (new sw.js release).
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "berlin" / "berlin_emergency_map.html"
OUT = Path(__file__).resolve().parent / "official"
WFS = "https://gdi.berlin.de/services/wfs/{}?service=WFS&version=2.0.0&request=GetFeature&typeNames={}&outputFormat=application/json&srsName=EPSG:4326"
LAYERS = {"feuerwehr": ("feuerwehr", "feuerwehr:a_feuerwehr_standorte"), "polizei": ("polizei", "polizei:a_polizei_wachen"),
          "kuehle_raeume": ("kuehle_raeume", "kuehle_raeume:kuehle_raeume")}
KINDS = ("fire_station", "volunteer_fire", "police", "cool_room")  # the kinds this script owns in the map
WHEEL = {"rollstuhlgerecht": "Wheelchair accessible.", "eingeschränkt rollstuhlgerecht": "Partly wheelchair accessible.",
         "nicht rollstuhlgerecht": "Not wheelchair accessible."}

FIRE_IN = {"FW", "FW + FF", "FW + FF/JF", "FW + FF/JF + LFW", "FW + LFW", "FW + TD", "FW + BehL"}
FIRE_OUT = {"FF/JF", "RW", "RW + FF/JF", "RW + ITH", "RTH"}
FIRE_VOL = {"FF/JF", "RW + FF/JF"}  # volunteer brigade stations: their own map layer, never on the sheet
# hospital pharmacies that OpenStreetMap lists as pharmacies (no public counter)
DROP_PHARMACY = {"Pharmacy: Hausapotheke - Vivantes Klinikum Neukölln", "Pharmacy: Krankenhaus-Apotheke"}
# typing errors in the source data, fixed for display (reported in the competition's data feedback)
ADDRESS_FIX = {"Edinburgerstraße 7": "Edinburger Straße 7"}


def street(s):
    """Write out abbreviated street names: the map cuts details at '. ', so 'Pankstr. 29' would lose its number."""
    s = re.sub(r"(?<=[a-zäöüß])str\.", "straße", s.strip())
    s = re.sub(r"\bStr\.", "Straße", s)
    return ADDRESS_FIX.get(s, s)


def features(name):
    f = json.loads((OUT / f"{name}.geojson").read_text())["features"]
    for x in f:
        g = x["geometry"]
        lon, lat = g["coordinates"] if g["type"] == "Point" else g["coordinates"][0]
        assert 52.3 < lat < 52.7 and 13.0 < lon < 13.8, (name, lat, lon)  # GeoJSON is lon, lat
        yield round(lat, 6), round(lon, 6), x["properties"]


def official_points():
    fire, vol, police = [], [], []
    for lat, lon, p in features("feuerwehr"):
        typ = p["wach_typ"].strip()
        if typ not in FIRE_IN | FIRE_OUT:
            sys.exit(f"unknown fire station type {typ!r} at {p['wach_name']}: decide and add it to FIRE_IN or FIRE_OUT")
        if typ in FIRE_IN:
            fire.append([lat, lon, "fire_station", "Fire station: " + p["wach_name"].strip(), street(p["adresse"])])
        elif typ in FIRE_VOL:
            vol.append([lat, lon, "volunteer_fire", "Volunteer fire station: Freiwillige Feuerwehr " + p["wach_name"].strip(),
                        street(p["adresse"]) + ". Staffed only when the volunteers are called out."])
    for lat, lon, p in features("polizei"):
        m = re.search(r"Abschnitt (\d+)", p["langbezeichnung"])
        assert m and p["offen"].strip() == "24/7", p
        police.append([lat, lon, "police", "Police: Abschnitt " + m.group(1), street(p["strasse"] + " " + p["hausnummer"])])
    cool = []
    for lat, lon, p in features("kuehle_raeume"):
        hours = "; ".join(x.strip() for x in (p["oeffnungszeiten"] or "").splitlines() if x.strip())
        det = street(p["adresse"]) + ". Open only in the summer heat season" + ("; opening hours (in German): " + hours if hours else "") + ". "
        det += WHEEL.get((p["rollstuhlgerechter_zugang"] or "").strip(), "")
        cool.append([lat, lon, "cool_room", "Cool room: " + p["kuehle_raeume"].strip(), det.strip()])
    assert 30 <= len(fire) <= 45 and 30 <= len(police) <= 45 and 50 <= len(cool) <= 400, (len(fire), len(police), len(cool))
    assert 20 <= len(vol) <= 60, len(vol)
    return sorted(fire, key=lambda p: p[3]) + sorted(vol, key=lambda p: p[3]) + sorted(police, key=lambda p: p[3]) + sorted(cool, key=lambda p: p[3])


def split_map():
    t = MAP.read_text()
    i = t.index("const PTS = ") + len("const PTS = ")
    pts, n = json.JSONDecoder().raw_decode(t[i:])
    return t[:i], pts, t[i + n:]


def changed(pts):
    keep = [p for p in pts if p[2] not in KINDS and not (p[2] == "pharmacy" and p[3] in DROP_PHARMACY)]
    return keep + official_points()


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "fetch":
        OUT.mkdir(exist_ok=True)
        for name, (svc, layer) in LAYERS.items():
            with urllib.request.urlopen(WFS.format(svc, layer), timeout=60) as r:
                d = json.load(r)
            (OUT / f"{name}.geojson").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
            print(name, len(d["features"]), "features")
        return
    if cmd not in ("apply", "check"):
        sys.exit(__doc__)
    head, pts, tail = split_map()
    new = changed(pts)
    old_k = {k: sum(p[2] == k for p in pts) for k in KINDS + ("pharmacy",)}
    new_k = {k: sum(p[2] == k for p in new) for k in KINDS + ("pharmacy",)}
    print("before", old_k, "after", new_k)
    others = lambda L: [p for p in L if p[2] not in KINDS + ("pharmacy",)]
    assert others(pts) == others(new), "other kinds changed"
    if cmd == "apply":
        MAP.write_text(head + json.dumps(new, ensure_ascii=False, separators=(",", ":")) + tail)
        print("wrote", MAP.relative_to(ROOT))


if __name__ == "__main__":
    main()
