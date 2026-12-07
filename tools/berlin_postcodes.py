"""Berlin postcode areas for the map's print screen: a point and a rough radius per postcode.

    python3 tools/berlin_postcodes.py fetch postcodes.json   # download the postcode boundaries (Overpass API)
    python3 tools/berlin_postcodes.py inline postcodes.json  # write them into the map as `const PLZ = {...};`

Data: OpenStreetMap relations tagged boundary=postal_code inside Berlin, © OpenStreetMap contributors, ODbL.
For each postcode: a point inside the area (the centroid, or the nearest inside point when the centroid falls
outside an odd shape) and the radius of a circle of the same area, in metres. Only Berlin's own postcodes
(10115-14199, and the area's note naming Berlin) are kept. Then run python3 build.py so sw.js gets the new release.

"""
import json
import math
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

MAP = Path(__file__).resolve().parent.parent / "content" / "berlin_emergency_map.html"
QUERY = '[out:json][timeout:240];area(3600062422)->.b;rel(area.b)["boundary"="postal_code"];out geom;'
LINE = re.compile(r"^const PLZ = .*;$", re.M)


def fetch(out):
    req = urllib.request.Request("https://overpass-api.de/api/interpreter",
                                 data=urllib.parse.urlencode({"data": QUERY}).encode(),
                                 headers={"User-Agent": "berlin-blackout-map/1"})
    with urllib.request.urlopen(req, timeout=300) as r:
        Path(out).write_bytes(r.read())


def rings(rel, role):
    """Join the member ways of one role end to end into closed rings of (lon, lat)."""
    parts = [[(p["lon"], p["lat"]) for p in m["geometry"]] for m in rel.get("members", [])
             if m["type"] == "way" and m.get("role", "outer") in role and m.get("geometry")]
    out = []
    while parts:
        cur = parts.pop()
        grew = True
        while cur[0] != cur[-1] and grew:
            grew = False
            for i, p in enumerate(parts):
                if p[0] == cur[-1]: cur = cur + p[1:]
                elif p[-1] == cur[-1]: cur = cur + p[::-1][1:]
                elif p[-1] == cur[0]: cur = p + cur[1:]
                elif p[0] == cur[0]: cur = p[::-1] + cur[1:]
                else: continue
                parts.pop(i); grew = True; break
        if len(cur) >= 4:
            out.append(cur)
    return out


def xy(lon, lat, lat0):
    """Local metres, good enough across a postcode."""
    return lon * 111320 * math.cos(math.radians(lat0)), lat * 110540


def area_centroid(ring, lat0):
    a = cx = cy = 0.0
    pts = [xy(lon, lat, lat0) for lon, lat in ring]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        c = x1 * y2 - x2 * y1
        a += c; cx += (x1 + x2) * c; cy += (y1 + y2) * c
    a /= 2
    return abs(a), (cx / (6 * a), cy / (6 * a)) if a else pts[0]


def inside(lon, lat, rs):
    n = False
    for r in rs:
        for (x1, y1), (x2, y2) in zip(r, r[1:]):
            if (y1 > lat) != (y2 > lat) and lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1):
                n = not n
    return n


def summarise(rel):
    outer, inner = rings(rel, ("outer", "")), rings(rel, ("inner",))
    if not outer:
        return None
    lat0 = sum(p[1] for r in outer for p in r) / sum(len(r) for r in outer)
    tot = sx = sy = 0.0
    for r, sign in [(r, 1) for r in outer] + [(r, -1) for r in inner]:
        a, (cx, cy) = area_centroid(r, lat0)
        tot += sign * a; sx += sign * a * cx; sy += sign * a * cy
    k = 111320 * math.cos(math.radians(lat0))
    lon, lat = sx / tot / k, sy / tot / 110540
    allr = outer + inner
    if not inside(lon, lat, allr):   # odd shape: the inside grid point nearest the centroid
        lons = [p[0] for r in outer for p in r]; lats = [p[1] for r in outer for p in r]
        best = None
        for i in range(1, 60):
            for j in range(1, 60):
                x = min(lons) + (max(lons) - min(lons)) * i / 60; y = min(lats) + (max(lats) - min(lats)) * j / 60
                if inside(x, y, allr):
                    d = ((x - lon) * k) ** 2 + ((y - lat) * 110540) ** 2
                    if best is None or d < best[0]: best = (d, x, y)
        if best:
            lon, lat = best[1], best[2]
    return round(lat, 5), round(lon, 5), int(round(math.sqrt(tot / math.pi), -1))


def inline(src):
    els = json.loads(Path(src).read_text(encoding="utf-8"))["elements"]
    out = {}
    for rel in els:
        tags = rel.get("tags", {})
        code = tags.get("postal_code", "")
        if not re.fullmatch(r"\d{5}", code) or not 10115 <= int(code) <= 14199:
            continue
        if "Berlin" not in tags.get("note", "Berlin"):
            print("skipped", code, tags.get("note"), file=sys.stderr); continue
        s = summarise(rel)
        if s:
            out[code] = list(s)
    out = dict(sorted(out.items()))
    line = "const PLZ = " + json.dumps(out, separators=(",", ":")) + ";"
    text = MAP.read_text(encoding="utf-8")
    assert len(LINE.findall(text)) == 1, "the map needs exactly one line starting `const PLZ = `"
    text = LINE.sub(lambda m: line, text)
    MAP.write_text(text, encoding="utf-8")
    print(f"wrote {len(out)} Berlin postcodes into {MAP.name} ({len(line)} bytes)")


if __name__ == "__main__":
    {"fetch": fetch, "inline": inline}[sys.argv[1]](sys.argv[2])
