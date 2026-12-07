"""The web map, built from the full map: a light page with a core base map inline, and one detail file.

    python3 tools/split_map.py          # writes berlin/berlin_emergency_map.html and berlin/map-detail.<hash>.json
    python3 tools/split_map.py sizes    # prints the sizes (raw and gzipped) and writes nothing

build.py runs this. The map is edited by hand in content/berlin_emergency_map.html: one self-contained file with
the whole base map inline (BASE for Berlin, BB for the Brandenburg surroundings). That file is also the map in the
zip (content/pack.txt), since it has to work opened from a file. For the web, where 8.6 MB is slow on a phone:

- the page, berlin/berlin_emergency_map.html: the same file with BASE and BB cut down to a core: motorways, main
  and secondary roads with their names (Brandenburg: down to L roads; its K roads and town streets are detail),
  rail lines, rivers, larger water, parks and forest, all simplified (TOL) and on a coarser grid (K); district borders, stations,
  places, U- and S-Bahn lines, postcodes and every point (PTS) stay as they are;
- the detail file, berlin/map-detail.<hash>.json: BASE and BB in full (without districts, stations and places,
  which the page has). The page loads it after its first render and draws it from zoom DETAIL_Z (set in the
  map's script), and the print screen waits for it before printing. The name carries a hash of the content, so a
  page of one release never loads another release's detail. sw.js keeps it offline with the page (build.py).
  The previous release's detail file stays deployed beside it (kept(); see there), for pages still open from it.

Deterministic: the same full map gives the same files. Only the page's `const DETAIL_URL = null;` line and the
BASE and BB lines differ from the full map, plus a comment at the top saying the page is built.
"""
import gzip
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "berlin_emergency_map.html"
APP = ROOT / "berlin"
PAGE = APP / "berlin_emergency_map.html"
DETAIL_GLOB = "map-detail.*.json"

# Simplification, in stored units (Q = 3 world pixels at zoom 18, about 1.1 m in Berlin): the core is drawn below
# zoom 13 and, until the detail file is in, at street zoom too, so it stays within a few metres of the real line.
# The core's points are also stored on a coarser grid of K units (the map's dec() multiplies by K, given as "k").
# Brandenburg's areas are already coarse in the full map, so they are simplified harder to make a difference.
TOL = {"BASE": {"road": 4, "line": 4, "area": 5}, "BB": {"road": 8, "line": 10, "area": 30}}   # 4.4 m ... 33 m
K = {"BASE": 2, "BB": 4}                        # 2.2 m and 4.4 m
MIN_AREA = 120 * 120                            # areas smaller than about 130 m x 130 m (bounding box) are detail
CORE_ROADS = {"BASE": {0, 1, 2}, "BB": {0, 1, 2}}   # road classes in the core (BB's class 3: K roads, town streets)
CORE_KEEP = {"BASE": ["stations", "districts"], "BB": ["places"]}   # kept in full in the page only

HEAD = ("<!-- Built by tools/split_map.py (python3 build.py) from content/berlin_emergency_map.html, with a light base map; "
        "the rest is in {detail}. Edit that file, not this one. -->\n")


def data_line(text, name):
    m = re.search(r"^const " + name + r" = (\{.*\});$", text, re.M)
    assert m, f"the map has no line `const {name} = {{...}};`"
    return m


def dump(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def decode(a, i0):
    """[x0, y0, dx, dy, ...] from index i0 -> absolute points [(x, y), ...] in stored units."""
    pts, x, y = [], 0, 0
    for i in range(i0, len(a), 2):
        x += a[i]; y += a[i + 1]
        pts.append((x, y))
    return pts


def encode(pts):
    out, px, py = [], 0, 0
    for x, y in pts:
        out += [x - px, y - py]
        px, py = x, y
    return out


def simplify(pts, tol):
    """Douglas-Peucker (iterative), keeping the end points."""
    n = len(pts)
    if n < 3:
        return list(pts)
    keep = [False] * n
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    t2 = tol * tol
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a]; bx, by = pts[b]
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        best, bi = -1.0, -1
        for i in range(a + 1, b):
            px, py = pts[i]
            if L2 == 0:
                d = (px - ax) ** 2 + (py - ay) ** 2
            else:
                c = (px - ax) * dy - (py - ay) * dx
                d = c * c / L2
            if d > best:
                best, bi = d, i
        if best > t2:
            keep[bi] = True
            stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]


def join(pieces):
    """Joins line pieces of the same key end to end (as the map's label code does): fewer, longer lines."""
    out = []
    by_key = {}
    for key, pts in pieces:
        by_key.setdefault(key, []).append(pts)
    for key in sorted(by_key, key=lambda k: (k[0], k[1])):
        parts = by_key[key]
        ends = {}
        for i, p in enumerate(parts):
            ends.setdefault(p[0], []).append(i)
            ends.setdefault(p[-1], []).append(i)
        used = [False] * len(parts)
        for i in range(len(parts)):
            if used[i]:
                continue
            used[i] = True
            cur = list(parts[i])
            for forward in (True, False):
                while True:
                    end = cur[-1] if forward else cur[0]
                    nxt = next((j for j in ends.get(end, []) if not used[j]), None)
                    if nxt is None:
                        break
                    used[nxt] = True
                    p = parts[nxt]
                    if forward:
                        cur += (p if p[0] == end else p[::-1])[1:]
                    else:
                        cur = (p if p[-1] == end else p[::-1])[:-1] + cur
            out.append((key, cur))
    return out


def ring_area(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (max(xs) - min(xs)) * (max(ys) - min(ys))


def core_part(d, which):
    """The core of BASE or BB: same structure, fewer and simpler features, names re-indexed."""
    out = {k: d[k] for k in CORE_KEEP[which]}
    tol, k = TOL[which], K[which]

    def thin(pts, t, ring):
        """Simplified to within t, then on the grid of k units, without repeated points; None if too small."""
        q = []
        for x, y in simplify(pts, t):
            p = (round(x / k), round(y / k))
            if not q or p != q[-1]:
                q.append(p)
        if ring and len(q) > 1 and q[0] == q[-1]:
            q.pop()
        return q if len(q) >= (3 if ring else 2) else None

    # roads: the core classes, joined by class and name, simplified
    pieces = [((r[0], r[1]), decode(r, 2)) for r in d["roads"] if r[0] in CORE_ROADS[which]]
    names, idx = [], {}
    roads = []
    for (c, n), pts in join(pieces):
        pts = thin(pts, tol["road"], False)
        if not pts:
            continue
        if n >= 0:
            name = d["names"][n]
            if name not in idx:
                idx[name] = len(names); names.append(name)
            n = idx[name]
        roads.append([c, n] + encode(pts))
    out["names"] = names
    out["roads"] = roads
    # rivers and rail: joined by type, simplified
    lines = []
    for (typ, _), pts in join([((l[0], 0), decode(l, 1)) for l in d["lines"]]):
        pts = thin(pts, tol["line"], False)
        if pts:
            lines.append([typ] + encode(pts))
    out["lines"] = lines
    # areas: big enough ones, each ring simplified; holes that become too small are dropped
    areas = []
    for a in d["areas"]:
        rings = [decode(r, 0) for r in a[1:]]
        if not rings or ring_area(rings[0]) < MIN_AREA:
            continue
        kept = []
        for i, r in enumerate(rings):
            if i and ring_area(r) < MIN_AREA:
                continue
            s = thin(r, tol["area"], True)
            if s:
                kept.append(encode(s))
        if kept:
            areas.append([a[0]] + kept)
    out["areas"] = areas
    out["k"] = k
    return out


def detail_part(d, which):
    return {k: v for k, v in d.items() if k not in CORE_KEEP[which]}


def split(text):
    """(page text, detail file name, detail bytes) for the full map's text."""
    mb, mbb = data_line(text, "BASE"), data_line(text, "BB")
    base, bb = json.loads(mb.group(1)), json.loads(mbb.group(1))
    detail = ("{\"v\":1,\"BASE\":" + dump(detail_part(base, "BASE")) + ",\"BB\":" + dump(detail_part(bb, "BB")) + "}\n").encode()
    name = f"map-detail.{hashlib.sha256(detail).hexdigest()[:12]}.json"
    assert text.count("\nconst DETAIL_URL = null;") == 1, "the map needs exactly one line `const DETAIL_URL = null;`"
    assert mb.start() < mbb.start()
    page = (text[:mb.start()] + "const BASE = " + dump(core_part(base, "BASE")) + ";"
            + text[mb.end():mbb.start()] + "const BB = " + dump(core_part(bb, "BB")) + ";" + text[mbb.end():])
    page = page.replace("\nconst DETAIL_URL = null;", f"\nconst DETAIL_URL = {json.dumps(name)};")
    assert page.startswith("<!doctype html>\n")
    page = page.replace("<!doctype html>\n", "<!doctype html>\n" + HEAD.format(detail=name), 1)
    return page, name, detail


def current():
    """What the built files should be: (page text, detail name, detail bytes)."""
    return split(SRC.read_text(encoding="utf-8"))


def detail_name(page):
    """The detail file a built page loads, or None (a page with the whole map inline)."""
    m = re.search(r'^const DETAIL_URL = "([^"]+)";$', page, re.M)
    return m.group(1) if m else None


def git(*args):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def kept(name):
    """The detail files that belong in berlin/ next to a page loading `name`: that one, and the previous release's,
    so that a page still open from the previous release (in a browser tab, not yet updated) can load its own.
    The previous one is the file the committed page loads; once that is the current one (the new release is
    committed), it is the older file committed with it, until the next release replaces it."""
    committed = detail_name(git("show", f"HEAD:{PAGE.relative_to(ROOT).as_posix()}"))
    if committed and committed != name:
        return {name, committed}
    in_head = {Path(f).name for f in git("ls-tree", "--name-only", "HEAD", "berlin/").split()
               if re.fullmatch(r"map-detail\.[0-9a-f]+\.json", Path(f).name)}
    return {name} | in_head


def write():
    page, name, detail = current()
    PAGE.write_text(page, encoding="utf-8")
    keep = kept(name)
    for old in APP.glob(DETAIL_GLOB):
        if old.name not in keep:
            old.unlink()
    (APP / name).write_bytes(detail)
    print(f"wrote {PAGE.relative_to(ROOT)} ({size(page.encode())}) and berlin/{name} ({size(detail)})")
    return name


def size(b):
    return f"{len(b) / 1e6:.2f} MB, {len(gzip.compress(b, 9)) / 1e6:.2f} MB gzipped"


def sizes():
    text = SRC.read_text(encoding="utf-8")
    page, name, detail = split(text)
    print("full map (zip):", size(text.encode()))
    print("page:          ", size(page.encode()))
    print("detail:        ", size(detail))
    for which in ("BASE", "BB"):
        m = data_line(page, which)
        d = json.loads(m.group(1))
        print(f"  core {which}: " + ", ".join(f"{k} {len(v)} ({size(dump(v).encode())})" for k, v in d.items() if isinstance(v, list)))


if __name__ == "__main__":
    {"sizes": sizes}.get(sys.argv[1] if len(sys.argv) > 1 else "", write)()
