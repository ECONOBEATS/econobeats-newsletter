#!/usr/bin/env python3
"""Build an edition: content + saved data -> one A4 page (HTML, then PDF).

    python3 scripts/build.py editions/2026-12-14            # every content.<lang>.json found
    python3 scripts/build.py editions/2026-12-14 ro

Reads   <edition>/content.<lang>.json, <edition>/data/numbers.json, <edition>/data/intraday.csv
Writes  <edition>/build/market-outlook-<date>-<lang>.html
        <edition>/market-outlook-<date>-<lang>.pdf   (through scripts/render.mjs, Chromium)

The chart and the {name} figures of the text are computed here from
the data files, never typed by hand. The build fails if the page does not fit on one A4 page or
has more words than a five-minute read (scripts/render.mjs).
"""
import csv
import datetime as dt
import glob
import json
import os
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal
from zoneinfo import ZoneInfo

from jinja2 import Environment, FileSystemLoader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NY = ZoneInfo("America/New_York")
MINUS = "−"


# ---------- number formatting (English: 7,066.2 / Romanian: 7.066,2) ----------

def fmt(x, decimals, lang, sign=False):
    # round half up on the decimal text of the number (23.25 -> 23.3), not on its binary float
    q = Decimal(repr(abs(x))).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    s = f"{q:,.{decimals}f}"
    if lang == "ro":
        s = s.replace(",", " ").replace(".", ",").replace(" ", ".")
    if x < 0:
        return MINUS + s
    return ("+" + s) if sign else s


# ---------- figures quoted in the text: computed here, written in the content as {name} ----------

def figures(numbers, lang):
    a, t10 = numbers["assets"], numbers["treasury"]["10 Yr"]
    fri = dt.date.fromisoformat(numbers["week_end_close"])
    thu = (fri - dt.timedelta(days=1)).isoformat()
    pct = lambda v, d=0: fmt(v, d, lang, sign=True) + "%"
    f = {
        "ust10": fmt(t10["level"], 2, lang) + "%",
        "ust10_prev": fmt(t10["prev"], 2, lang) + "%",
        "spx_week": pct(a["^GSPC"]["week_pct"], 1),
        "spx_thu": pct(a["^GSPC"]["days"][thu]["pct"], 1),
        "brent_fri": pct(a["BZ=F"]["days"][fri.isoformat()]["pct"], 1),
        "brent_week": pct(a["BZ=F"]["week_pct"], 1),
        "brent_close": fmt(a["BZ=F"]["close"], 0, lang),
        "spx_thu_abs": fmt(abs(a["^GSPC"]["days"][thu]["pct"]), 1, lang) + "%",
    }
    for sym in ("NBIS", "CRWV", "VRT", "MU", "ORCL", "NVDA", "CAT"):
        if sym in a:
            f[sym.lower() + "_w"] = pct(a[sym]["week_pct"])
            f[sym.lower() + "_ytd"] = pct(a[sym]["ytd_pct"])
    return f


def fill(o, f):
    """Replace {name} in every text of the content with the computed figure; an unknown name stops the build."""
    if isinstance(o, str):
        return o.format_map(f) if "{" in o else o
    if isinstance(o, list):
        return [fill(x, f) for x in o]
    if isinstance(o, dict):
        return {k: fill(v, f) for k, v in o.items()}
    return o


# ---------- chart: the S&P 500's change on each day of the week, one bar a day ----------

def chart_svg(edition_dir, numbers, c, lang):
    """Five bars, one colour; the day the edition is about is orange. No grid, only the zero line."""
    W, H = 660, int(c.get("layout", {}).get("chart_height", 330))
    ink, ink2, blue, acc = "#16181C", "#5A6069", "#1060D0", "#FF6A00"
    fri = dt.date.fromisoformat(numbers["week_end_close"])
    days = [(fri - dt.timedelta(days=4 - i)).isoformat() for i in range(5)]
    vals = [numbers["assets"]["^GSPC"]["days"][d]["pct"] for d in days]
    hi_i = c["chart"].get("highlight", 3)                 # index of the orange bar
    top, bottom = 96, H - 78                              # room for labels above and below the bars
    vmax, vmin = max(max(vals), 0.0), min(min(vals), 0.0)
    y = lambda v: top + (vmax - v) / (vmax - vmin) * (bottom - top)
    seg, bw = W / 5, 84
    fs = round(9.6 * W / 249.4, 1)                        # chart text is the page's text size (--sm, 9.6 pt) on the 88 mm column
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{c["chart"]["caption"]}" '
         f'font-family="Geist, Arial, sans-serif">']
    o.append(f'<line x1="0" y1="{y(0):.1f}" x2="{W}" y2="{y(0):.1f}" stroke="#C9CDD3" stroke-width="1.5"/>')
    for i, v in enumerate(vals):
        cx = seg * (i + .5)
        h = max(abs(y(v) - y(0)), 3)
        yy = y(0) - h if v >= 0 else y(0)
        r = min(5, h / 2)
        # square at the zero line, rounded at the data end
        if v >= 0:
            d = f"M{cx - bw / 2:.1f},{yy + h:.1f} v{-(h - r):.1f} q0,{-r} {r},{-r} h{bw - 2 * r:.1f} q{r},0 {r},{r} v{h - r:.1f} z"
        else:
            d = f"M{cx - bw / 2:.1f},{yy:.1f} v{h - r:.1f} q0,{r} {r},{r} h{bw - 2 * r:.1f} q{r},0 {r},{-r} v{-(h - r):.1f} z"
        o.append(f'<path d="{d}" fill="{acc if i == hi_i else blue}"/>')
        label = fmt(v, 1, lang, sign=round(abs(v), 1) > 0) + "%"   # a day that did not move reads 0.0%, without a sign
        ly = (yy - 12) if v >= 0 else (yy + h + 34)
        o.append(f'<text x="{cx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{label}</text>')
        o.append(f'<text x="{cx:.1f}" y="{H - 10}" text-anchor="middle" font-size="{fs}" fill="{ink2}">{c["chart"]["day_labels"][i]}</text>')
    for note in c["chart"].get("notes", []):              # a short remark above one day, on one or two lines
        cx = seg * (note["day"] + .5)
        lines = note["text"].split("|")
        for k, line in enumerate(lines):
            o.append(f'<text x="{cx:.1f}" y="{30 + k * 28}" text-anchor="middle" font-size="{fs}" fill="{ink}">{line}</text>')
    o.append("</svg>")
    return "\n".join(o)


# ---------- build ----------

def build(edition_dir, lang):
    edition_dir = os.path.abspath(edition_dir)
    date = os.path.basename(edition_dir)
    numbers = json.load(open(os.path.join(edition_dir, "data", "numbers.json")))
    c = fill(json.load(open(os.path.join(edition_dir, f"content.{lang}.json"))), figures(numbers, lang))
    env = Environment(loader=FileSystemLoader(os.path.join(ROOT, "template")), autoescape=False,
                      trim_blocks=True, lstrip_blocks=True)
    out_dir = os.path.join(edition_dir, "build")
    os.makedirs(out_dir, exist_ok=True)
    rel = os.path.relpath(ROOT, out_dir)
    html = env.get_template("edition.html.j2").render(
        lang=lang, c=c, chart_svg=chart_svg(edition_dir, numbers, c, lang),
        css_href=f"{rel}/template/edition.css", logo_href=f"{rel}/brand/logo.png")
    # the stylesheet resolves fonts relative to itself (../brand/fonts)
    html_path = os.path.join(out_dir, f"market-outlook-{date}-{lang}.html")
    open(html_path, "w", encoding="utf-8").write(html)
    pdf_path = os.path.join(edition_dir, f"market-outlook-{date}-{lang}.pdf")
    png_path = os.path.join(out_dir, f"market-outlook-{date}-{lang}.png")
    subprocess.run(["node", os.path.join(ROOT, "scripts", "render.mjs"), html_path, pdf_path, png_path], check=True)
    from pypdf import PdfReader
    pages = len(PdfReader(pdf_path).pages)
    if pages != 1:
        raise SystemExit(f"{pdf_path}: {pages} pages, the edition must be exactly one A4 page")
    return pdf_path


def main():
    edition_dir = sys.argv[1]
    langs = sys.argv[2:] or sorted(os.path.basename(p).split(".")[1] for p in glob.glob(os.path.join(edition_dir, "content.*.json")))
    for lang in langs:
        print("built", build(edition_dir, lang))


if __name__ == "__main__":
    main()
