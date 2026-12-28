#!/usr/bin/env python3
"""Pictures from NASA's Image and Video Library (images.nasa.gov) for a thematic report.

    python3 thematic/scripts/nasa.py search "copper mine"
    python3 thematic/scripts/nasa.py add <edition> <key> <nasa_id> [--size large|orig|medium]

NASA's own pictures are not under copyright and may be reused with the credit "NASA" (media usage guidelines,
www.nasa.gov/nasa-brand-center/images-and-media); a picture that names another rights holder in its record is not
taken. `add` downloads the file to <edition>/images/<key>.jpg and writes its record (title, id, date, centre, credit,
description, source page) into <edition>/images.json, the list the build checks every picture against.
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request

API = "https://images-api.nasa.gov"
UA = {"User-Agent": "Mozilla/5.0"}


def get(url, timeout=60):
    for attempt in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
        except Exception:
            if attempt == 3:
                raise
            time.sleep(4 * (attempt + 1))


def search(q):
    items = json.loads(get(f"{API}/search?" + urllib.parse.urlencode({"q": q, "media_type": "image"})))["collection"]["items"]
    for it in items[:25]:
        d = it["data"][0]
        print(f'{d["nasa_id"][:30]:30} {d.get("date_created", "")[:10]} {(d.get("center") or ""):5} {d["title"][:90]}')


def add(edition, key, nasa_id, size="large"):
    d = json.loads(get(f"{API}/search?" + urllib.parse.urlencode({"nasa_id": nasa_id})))["collection"]["items"][0]["data"][0]
    text = " ".join(str(d.get(k, "")) for k in ("description", "secondary_creator", "photographer")).lower()
    if "©" in text or "copyright" in text or "courtesy of" in text and "nasa" not in text:
        sys.exit(f"{nasa_id}: the record names another rights holder; not taken")
    files = [x["href"] for x in json.loads(get(f"{API}/asset/{urllib.parse.quote(nasa_id)}"))["collection"]["items"]]
    pick = next((f for f in files if f.lower().endswith(f"~{size}.jpg")), None) or next(f for f in files if f.lower().endswith(".jpg"))
    os.makedirs(os.path.join(edition, "images"), exist_ok=True)
    path = os.path.join(edition, "images", key + ".jpg")
    with open(path, "wb") as f:
        f.write(get(pick.replace(" ", "%20").replace("http://", "https://"), timeout=180))
    reg_path = os.path.join(edition, "images.json")
    reg = json.load(open(reg_path, encoding="utf-8")) if os.path.exists(reg_path) else {}
    reg[key] = {
        "title": d["title"], "source_page": f"https://images.nasa.gov/details/{nasa_id}", "original_file": pick,
        "author": d.get("photographer") or d.get("secondary_creator") or "NASA", "credit": "NASA" if not d.get("secondary_creator") else d["secondary_creator"],
        "licence": "Public domain (NASA)", "licence_url": "https://www.nasa.gov/nasa-brand-center/images-and-media/",
        "commercial_use": True, "share_alike": False, "date": d.get("date_created", "")[:10],
        "description": " ".join(str(d.get("description", "")).split())[:400], "file": f"images/{key}.jpg", "kind": "photograph",
        "source": "NASA Image and Video Library", "retrieved": dt.date.today().isoformat(), "checked_by": "nasa.py: record read, no other rights holder named",
    }
    json.dump(reg, open(reg_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(key, d["title"], "|", reg[key]["credit"], "|", os.path.getsize(path) // 1024, "KB")
    print("  ", reg[key]["description"][:300])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["search"]:
        search(a[1])
    elif a[:1] == ["add"]:
        add(a[1], a[2], a[3], a[5] if a[4:5] == ["--size"] else "large")
    else:
        sys.exit(__doc__)
