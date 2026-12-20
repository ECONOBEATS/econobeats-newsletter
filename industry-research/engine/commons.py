#!/usr/bin/env python3
"""Image research on Wikimedia Commons: search, read the licence of each file, download the ones chosen.

    python3 industry-research/engine/commons.py search "EUV lithography" [--limit 20]
    python3 industry-research/engine/commons.py category "Extreme ultraviolet lithography" [--min 1600]
    python3 industry-research/engine/commons.py info "File:Silicon wafer.jpg" ...
    python3 industry-research/engine/commons.py add <edition> <key> "File:Name.jpg" [--width 2000]

`search` and `info` print, for each file: size, licence, author, whether the licence allows commercial reuse.
`add` downloads the file into <edition>/images/<key>.<ext> and writes its entry (source page, author, licence,
licence URL, attribution line, date retrieved) into <edition>/images.json, the image and licensing registry.
Only licences that allow commercial reuse are accepted (public domain, CC0, CC BY, CC BY-SA); anything else stops.
The build (engine/build.py) refuses an image that has no entry in the registry.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "IndustryResearchBuild/1.0 (image licence check; python urllib)"}
OK = re.compile(r"^(pd|public domain|cc0|cc[ -]by([ -]sa)?[ -]\d)", re.I)


def call(**params):
    params.update(format="json", formatversion="2")
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(5):
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read())
            if "error" in r:
                raise RuntimeError(r["error"].get("info", "API error"))
            return r
        except Exception as e:                      # the API answers 429 when asked too fast
            if attempt == 4:
                raise
            time.sleep(6 * (attempt + 1))


def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", str(s or "")))).strip()


def info(titles, width=None):
    out = []
    for i in range(0, len(titles), 20):
        p = dict(action="query", prop="imageinfo", titles="|".join(titles[i:i + 20]),
                 iiprop="url|size|mime|extmetadata")
        if width:
            p["iiurlwidth"] = width
        for page in call(**p)["query"]["pages"]:
            ii = (page.get("imageinfo") or [None])[0]
            if not ii:
                continue
            m = {k: strip(v.get("value", "")) for k, v in ii.get("extmetadata", {}).items()}
            lic = m.get("LicenseShortName", "")
            out.append({
                "title": page["title"], "page": ii["descriptionurl"], "url": ii["url"], "thumb": ii.get("thumburl"),
                "width": ii["width"], "height": ii["height"], "mime": ii["mime"],
                "licence": lic, "licence_url": m.get("LicenseUrl", ""), "author": m.get("Artist", ""),
                "credit": m.get("Credit", ""), "description": m.get("ImageDescription", "")[:300],
                "date": m.get("DateTimeOriginal", ""), "attribution_required": m.get("AttributionRequired", ""),
                "commercial_ok": bool(OK.match(lic)),
            })
    return out


def search(query, limit=20):
    hits = call(action="query", list="search", srsearch=query + " filetype:bitmap", srnamespace="6", srlimit=str(limit))
    return info([h["title"] for h in hits["query"]["search"]])


def category(name, limit=200):
    """Every file of a Commons category (not the search engine, which is often too busy)."""
    titles, cont = [], {}
    while len(titles) < limit:
        r = call(action="query", list="categorymembers", cmtitle="Category:" + name, cmtype="file", cmlimit="200", **cont)
        titles += [m["title"] for m in r["query"]["categorymembers"]]
        if "continue" not in r:
            break
        cont = {"cmcontinue": r["continue"]["cmcontinue"]}
    return info(titles[:limit])


def show(rows):
    for r in rows:
        flag = "OK " if r["commercial_ok"] else "NO "
        print(f'{flag}{r["width"]}x{r["height"]}  [{r["licence"]}]  {r["title"]}\n     by {r["author"][:90]} | {r["description"][:150]}')


def add(edition, key, title, width=1920):
    r = info([title], width)[0]
    if not r["commercial_ok"]:
        raise SystemExit(f'{title}: licence "{r["licence"]}" does not clearly allow commercial reuse; not added')
    ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}.get(r["mime"], "jpg")
    src = r["thumb"] if (r["thumb"] and r["width"] > width) else r["url"]
    os.makedirs(os.path.join(edition, "images"), exist_ok=True)
    path = os.path.join(edition, "images", f"{key}.{ext}")
    data = urllib.request.urlopen(urllib.request.Request(src, headers=UA), timeout=120).read()
    open(path, "wb").write(data)
    reg_path = os.path.join(edition, "images.json")
    reg = json.load(open(reg_path)) if os.path.exists(reg_path) else {}
    pd = r["licence"].lower().startswith(("pd", "public domain", "cc0"))
    reg[key] = {
        "file": f"images/{key}.{ext}", "kind": "photograph", "source": "Wikimedia Commons", "source_page": r["page"],
        "original_file": r["url"], "title": r["title"], "author": r["author"], "credit": r["credit"],
        "licence": r["licence"], "licence_url": r["licence_url"], "commercial_use": True,
        "attribution": (r["author"] or r["credit"] or "Wikimedia Commons") + ("" if pd else f', {r["licence"]}'),
        "share_alike": "sa" in r["licence"].lower(), "original_size": [r["width"], r["height"]],
        "retrieved": dt.date.today().isoformat(), "description": r["description"], "checked_by": "licence read from the file page through the Commons API",
    }
    json.dump(reg, open(reg_path, "w"), indent=2, ensure_ascii=False)
    print("added", key, "->", path, f'({len(data) // 1024} KB, {r["licence"]})')


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    def opt(name, default):
        if name not in args:
            return default
        i = args.index(name)
        value = int(args[i + 1])
        del args[i:i + 2]
        return value
    if cmd == "search":
        limit = opt("--limit", 20)
        show(search(" ".join(args), limit))
    elif cmd == "category":                              # photographs at least --min pixels wide, reusable commercially
        limit, least = opt("--limit", 200), opt("--min", 1600)
        show([r for r in category(" ".join(args), limit) if r["commercial_ok"] and r["width"] >= least and r["mime"] == "image/jpeg"])
    elif cmd == "info":
        show(info(args))
    elif cmd == "add":
        width = opt("--width", 2000)
        add(args[0], args[1], args[2], width)
