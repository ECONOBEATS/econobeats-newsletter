#!/usr/bin/env python3
"""Photographs for a thematic report, from Wikimedia Commons, each with its licence on record.

    python3 thematic/scripts/commons.py search "open pit copper mine" [--limit 20] [--min 2000]
    python3 thematic/scripts/commons.py info "File:Name.jpg" ["File:Other.jpg" ...]
    python3 thematic/scripts/commons.py add <edition> <key> "File:Name.jpg" [--width 2400]

`search` and `info` print size, licence, author and date for each file. `add` downloads the picture into
<edition>/images/<key>.jpg and writes its entry into <edition>/images.json (source page, author, licence, licence
address, date retrieved). Only licences that allow commercial reuse pass: public domain, CC0, CC BY, CC BY-SA.
The build refuses a picture that has no entry in images.json, and prints every credit on the last page.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "ThematicReportBuild/1.0 (image licence check; python urllib)"}
FREE = re.compile(r"^(pd|public domain|cc0|cc[ -]by([ -]sa)?[ -]\d)", re.I)


def get(url, timeout=60):
    for attempt in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
        except urllib.error.HTTPError as e:                     # Wikimedia asks clients to wait as long as it says
            if e.code != 429 or attempt == 5:
                raise
            wait = e.headers.get("Retry-After", "")
            time.sleep(min(int(wait) + 2, 90) if wait.isdigit() else 8 * (attempt + 1))
        except Exception:
            if attempt == 5:
                raise
            time.sleep(5 * (attempt + 1))


def api(**params):
    params.update(format="json", formatversion="2")
    for attempt in range(5):
        r = json.loads(get(API + "?" + urllib.parse.urlencode(params), timeout=40))
        if "error" not in r:
            return r
        if attempt == 4:                                        # e.g. the search engine answering "too busy"
            raise RuntimeError(r["error"].get("info", "API error"))
        time.sleep(8 * (attempt + 1))


def plain(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", str(s or "")))).strip()


def info(titles, width=None):
    out = []
    for i in range(0, len(titles), 20):
        p = dict(action="query", titles="|".join(titles[i:i + 20]), prop="imageinfo",
                 iiprop="url|size|extmetadata|mime", iiextmetadatafilter="LicenseShortName|LicenseUrl|Artist|Credit|ImageDescription|DateTimeOriginal|UsageTerms")
        if width:
            p["iiurlwidth"] = width
        for page in api(**p)["query"]["pages"]:
            ii = (page.get("imageinfo") or [None])[0]
            if not ii:
                continue
            m = {k: plain(v.get("value")) for k, v in ii.get("extmetadata", {}).items()}
            lic = m.get("LicenseShortName", "")
            out.append({
                "title": page["title"], "mime": ii.get("mime"), "size": [ii.get("width"), ii.get("height")],
                "licence": lic, "licence_url": m.get("LicenseUrl", ""), "author": m.get("Artist", ""), "credit": m.get("Credit", ""),
                "date": m.get("DateTimeOriginal", ""), "description": m.get("ImageDescription", "")[:300],
                "commercial_use": bool(FREE.match(lic)), "share_alike": "sa" in lic.lower(),
                "source_page": ii.get("descriptionurl"), "original_file": ii.get("url"), "thumb": ii.get("thumburl"),
            })
    return out


def show(rows, min_width=0):
    for r in rows:
        if (r["size"][0] or 0) < min_width or r["mime"] not in ("image/jpeg", "image/png"):
            continue
        ok = "ok " if r["commercial_use"] else "NO "
        print(f'{ok}{r["size"][0]}x{r["size"][1]}  {r["licence"]:<16} {r["title"]}\n      {r["author"][:60]} | {r["date"][:10]} | {r["description"][:150]}')


def main():
    a = sys.argv[1:]
    opt = lambda name, default=None: (a[a.index(name) + 1] if name in a else default)
    if not a:
        sys.exit(__doc__)
    if a[0] == "search":
        hits = api(action="query", list="search", srsearch=a[1] + " filetype:bitmap", srnamespace="6", srlimit=opt("--limit", "20"))["query"]["search"]
        show(info([h["title"] for h in hits]), int(opt("--min", "0")))
    elif a[0] == "info":
        show(info([t for t in a[1:] if not t.startswith("--")]))
    elif a[0] == "add":
        edition, key, title = a[1], a[2], a[3]
        width = int(opt("--width", "2400"))
        r = info([title], width)[0]
        if not r["commercial_use"]:
            sys.exit(f'STOP: licence "{r["licence"]}" does not clearly allow commercial reuse: {title}')
        url = r["thumb"] if r["thumb"] and r["size"][0] > width else r["original_file"]
        os.makedirs(os.path.join(edition, "images"), exist_ok=True)
        ext = ".png" if r["mime"] == "image/png" else ".jpg"
        path = os.path.join(edition, "images", key + ext)
        with open(path, "wb") as f:
            f.write(get(url, timeout=120))
        reg_path = os.path.join(edition, "images.json")
        reg = json.load(open(reg_path, encoding="utf-8")) if os.path.exists(reg_path) else {}
        reg[key] = {k: r[k] for k in ("title", "source_page", "original_file", "author", "credit", "licence", "licence_url", "commercial_use", "share_alike", "date", "description")}
        reg[key].update(file=f"images/{key}{ext}", kind="photograph", source="Wikimedia Commons", retrieved=dt.date.today().isoformat(),
                        checked_by="licence read from the file page through the Commons API")
        json.dump(reg, open(reg_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f'{path}  {os.path.getsize(path) // 1024} KB  {r["licence"]}  {r["author"][:60]}')
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
