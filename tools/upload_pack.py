"""Uploads the offline zips to the "offline-pack" release, keeping their download counts.

    python3 tools/upload_pack.py upload dist     # in the workflow, after build.py pack dist (needs gh and GH_TOKEN)
    python3 tools/upload_pack.py counts          # downloads so far, per zip

GitHub counts the downloads of each release file, but replacing a file starts its count at 0. So a zip is replaced
only when its contents changed (its list of file checksums, the MANIFEST, differs from the uploaded one; the zip itself
differs on every build because of file dates), and before that its count so far is added to a running total, kept in
an HTML comment in the release notes (invisible on the release page).
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REL = "offline-pack"
PAIRS = [("berlin-blackout-offline.zip", "berlin-blackout-offline-MANIFEST.txt"),
         ("berlin-blackout-offline-de.zip", "berlin-blackout-offline-de-MANIFEST.txt")]
NOTES = ("The Berlin Blackout emergency sheet, map and guides as one download for phones, in English "
         "(berlin-blackout-offline.zip) and German (berlin-blackout-offline-de.zip). Rebuilt when their contents change.")


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def release():
    try:
        return json.loads(gh("api", f"repos/{{owner}}/{{repo}}/releases/tags/{REL}"))
    except subprocess.CalledProcessError:
        return None


def saved_counts(body):
    m = re.search(r"<!-- counts (\{.*?\}) -->", body or "")
    return json.loads(m.group(1)) if m else {}


def core(manifest):
    """The manifest without its dated first line and the zip's own checksum."""
    return "\n".join(l for l in manifest.splitlines()[1:] if not l.startswith("Zip: ")).strip()


def upload(dist):
    rel = release()
    if rel is None:
        gh("release", "create", REL, "--title", "Offline pack", "--notes", NOTES)
        rel = release()
    assets = {a["name"]: a for a in rel["assets"]}
    counts = saved_counts(rel["body"])
    changed = []
    with tempfile.TemporaryDirectory() as tmp:
        for zname, mname in PAIRS:
            new = (dist / mname).read_text(encoding="utf-8")
            old = None
            if zname in assets and mname in assets:
                gh("release", "download", REL, "-p", mname, "-D", tmp, "--clobber")
                old = (Path(tmp) / mname).read_text(encoding="utf-8")
            if old is not None and core(old) == core(new):
                print(f"{zname}: unchanged, kept (downloads so far: {counts.get(zname, 0) + assets[zname]['download_count']})")
                continue
            if zname in assets:
                counts[zname] = counts.get(zname, 0) + assets[zname]["download_count"]
            changed += [str(dist / zname), str(dist / mname)]
            print(f"{zname}: changed, replacing (downloads before: {counts.get(zname, 0)})")
    if changed:
        # the totals first: if the upload then fails, a count is at worst counted twice, never lost
        gh("release", "edit", REL, "--notes", NOTES + f"\n\n<!-- counts {json.dumps(counts, sort_keys=True)} -->")
        gh("release", "upload", REL, *changed, "--clobber")


def show_counts():
    rel = release()
    assets = {a["name"]: a for a in rel["assets"]}
    counts = saved_counts(rel["body"])
    for zname, _ in PAIRS:
        now = assets[zname]["download_count"] if zname in assets else 0
        print(f"{zname}: {counts.get(zname, 0) + now} downloads")


if __name__ == "__main__":
    if sys.argv[1:2] == ["upload"] and len(sys.argv) == 3:
        upload(Path(sys.argv[2]))
    elif sys.argv[1:] == ["counts"]:
        show_counts()
    else:
        sys.exit(__doc__)
