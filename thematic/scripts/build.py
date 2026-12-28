#!/usr/bin/env python3
"""Build a thematic report: content + computed figures + charts + pictures -> HTML -> PDF.

    python3 thematic/scripts/build.py thematic/editions/<slug> [ro] [en]

Reads   <edition>/edition.json            the edition's settings; "module" names the script with its numbers() and charts()
        <edition>/data/study.json         the edition's own counts (written by its study script)
        <edition>/content.<lang>.json     the text; figures are written as {name} and filled in here
        <edition>/images.json             every picture with its source, author and licence (commons.py, nasa.py)
Writes  <edition>/build/                  the HTML, the pictures at print size, one preview per page
        <edition>/thematic-<slug>-<lang>.pdf

The build stops if the text names a figure that was not computed, if a picture is not in images.json, if its credit
is missing from the last page, or if a page overflows, has the wrong size or misses the fonts (render.mjs).
"""
import importlib
import re
import json
import os
import subprocess
import sys

from jinja2 import Environment, FileSystemLoader
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)


def fill(o, f):
    """Replace {name} in every text with the computed figure; an unknown name stops the build."""
    if isinstance(o, str):
        o = o.format_map(f) if "{" in o else o
        return re.sub(r"\b(USD|EUR|CNY) (?=\d)", "\\1\u00a0", o)      # the code and its figure stay on one line
    if isinstance(o, list):
        return [fill(x, f) for x in o]
    if isinstance(o, dict):
        return {k: fill(v, f) for k, v in o.items()}
    return o


def pictures(edition, cfg, used, out_dir):
    """Each picture the pages use, cut and scaled for print (about 250 dots per inch across the page)."""
    reg = json.load(open(os.path.join(edition, "images.json"), encoding="utf-8"))
    os.makedirs(os.path.join(out_dir, "img"), exist_ok=True)
    out = {}
    for key in used:
        if key not in reg:
            raise SystemExit(f"picture '{key}' is not in images.json: add it with commons.py or nasa.py, with its licence")
        im = Image.open(os.path.join(edition, reg[key]["file"])).convert("RGB")
        crop = cfg.get("crop", {}).get(key)                 # [left, top, right, bottom] as shares of the picture
        if crop:
            w, h = im.size
            im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
        if im.width > 2100:
            im = im.resize((2100, round(im.height * 2100 / im.width)), Image.LANCZOS)
        im.save(os.path.join(out_dir, "img", key + ".jpg"), quality=82, optimize=True)
        out[key] = f"img/{key}.jpg"
    return out, reg


def build(edition, lang):
    edition = os.path.abspath(edition)
    cfg = json.load(open(os.path.join(edition, "edition.json"), encoding="utf-8"))
    study = json.load(open(os.path.join(edition, "data", "study.json"), encoding="utf-8"))
    mod = importlib.import_module(cfg["module"])
    c = fill(json.load(open(os.path.join(edition, f"content.{lang}.json"), encoding="utf-8")), mod.numbers(study, lang))
    if not 4 <= len(c["pages"]) <= 5:
        raise SystemExit(f'{len(c["pages"])} pages: a thematic report has four or five')
    out_dir = os.path.join(edition, "build")
    used = [pg["cover"]["photo"] if pg.get("cover") else pg["band"].get("photo") for pg in c["pages"]]
    img, reg = pictures(edition, cfg, [k for k in used if k], out_dir)
    last = json.dumps(c["pages"][-1], ensure_ascii=False)
    for key in img:                                         # the author of every picture is named on the last page
        name = reg[key]["author"].split(",")[0].strip()
        if name not in last and reg[key]["credit"] not in last:
            raise SystemExit(f"the last page does not credit '{name}' for picture '{key}'")
    env = Environment(loader=FileSystemLoader(os.path.join(ROOT, "thematic", "template")), autoescape=False, trim_blocks=True, lstrip_blocks=True)
    rel = os.path.relpath(ROOT, out_dir)
    html = env.get_template("report.html.j2").render(lang=lang, c=c, charts=mod.charts(study, lang), img=img,
                                                     css_href=f"{rel}/thematic/template/report.css", logo_href=f"{rel}/brand/logo.png")
    name = f'thematic-{cfg["slug"]}-{lang}'
    html_path = os.path.join(out_dir, name + ".html")
    open(html_path, "w", encoding="utf-8").write(html)
    pdf_path = os.path.join(edition, name + ".pdf")
    subprocess.run(["node", os.path.join(HERE, "render.mjs"), html_path, pdf_path, os.path.join(out_dir, name), str(len(c["pages"]))], check=True)
    from pypdf import PdfReader
    n = len(PdfReader(pdf_path).pages)
    if n != len(c["pages"]):
        raise SystemExit(f"{pdf_path}: {n} pages in the PDF, {len(c['pages'])} in the content")
    print(pdf_path, os.path.getsize(pdf_path) // 1024, "KB")
    return pdf_path


if __name__ == "__main__":
    langs = sys.argv[2:] or ["ro"]
    for lang in langs:
        build(sys.argv[1], lang)
