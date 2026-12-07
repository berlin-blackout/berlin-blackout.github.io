"""One-off: store the map's line and area coordinates (BASE, BB, ROUTES) at about 1 m instead of about 0.36 m.

The coordinates are world pixels at zoom 18 (2^26 across the world; about 0.36 m in Berlin), stored as a
first point and then differences. This rounds every point to a multiple of Q units (Q = 3: about 1.1 m),
stores the differences divided by Q (the map's dec() multiplies them back), and drops points that become
duplicates. Station and place coordinates are left as they are.

    python3 tools/quantise_map.py      # rewrites berlin/berlin_emergency_map.html; then python3 build.py
"""
import json
import re
from pathlib import Path

Q = 3
MAP = Path(__file__).resolve().parent.parent / "berlin" / "berlin_emergency_map.html"


def requant(a, i0, ring):
    """a[i0:] is x0, y0, dx, dy, ...: returns the same list in units of Q, without repeated points."""
    out, px, py, x, y = [], None, None, 0, 0
    pts = []
    for i in range(i0, len(a), 2):
        x += a[i]; y += a[i + 1]
        qx, qy = round(x / Q), round(y / Q)
        if pts and (qx, qy) == pts[-1]:
            continue
        pts.append((qx, qy))
    need = 3 if ring else 2
    while len(pts) < need:   # a feature smaller than the step: keep its shape count, not its size
        pts.append(pts[-1])
    for qx, qy in pts:
        if px is None: out += [qx, qy]
        else: out += [qx - px, qy - py]
        px, py = qx, qy
    return list(a[:i0]) + out


def main():
    text = MAP.read_text(encoding="utf-8")
    assert "x += a[i] * Q" not in text, "already quantised"
    for name in ("BASE", "BB", "ROUTES"):
        m = re.search(r"^const " + name + r" = (\{.*\});$", text, re.M)
        d = json.loads(m.group(1))
        if "areas" in d: d["areas"] = [[a[0]] + [requant(r, 0, True) for r in a[1:]] for a in d["areas"]]
        if "districts" in d: d["districts"] = [[a[0]] + [requant(r, 0, True) for r in a[1:]] for a in d["districts"]]
        if "lines" in d: d["lines"] = [requant(l, 1, False) for l in d["lines"]]
        if "roads" in d: d["roads"] = [requant(r, 2, False) for r in d["roads"]]
        new = "const " + name + " = " + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";"
        print(f"{name}: {len(m.group(0)):,} -> {len(new):,} bytes")
        text = text[:m.start()] + new + text[m.end():]
    old = "for (let i = i0, j = 0; i < a.length; i += 2, j += 2) { x += a[i]; y += a[i + 1]; o[j] = x; o[j + 1] = y; }"
    assert text.count(old) == 1
    text = text.replace(old, "for (let i = i0, j = 0; i < a.length; i += 2, j += 2) { x += a[i] * Q; y += a[i + 1] * Q; o[j] = x; o[j + 1] = y; }")
    old = "function dec(a, i0) {"
    text = text.replace(old, "// Line and area coordinates are stored in steps of Q world pixels at zoom 18 (Q = 3: about 1.1 m in Berlin;\n"
                             "// tools/quantise_map.py), as a first point and then differences.\nconst Q = " + str(Q) + ";\n" + old)
    MAP.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
