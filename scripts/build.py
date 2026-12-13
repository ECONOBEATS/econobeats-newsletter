#!/usr/bin/env python3
"""Build an edition: content + saved data -> one A4 page (HTML, then PDF).

    python3 scripts/build.py editions/2026-12-14            # every content.<lang>.json found
    python3 scripts/build.py editions/2026-12-14 ro

Reads   <edition>/content.<lang>.json, <edition>/data/numbers.json, <edition>/data/intraday.csv
Writes  <edition>/build/market-outlook-<date>-<lang>.html
        <edition>/market-outlook-<date>-<lang>.pdf   (through scripts/render.mjs, Chromium)

The numbers in the stat row, the chart and the {name} figures of the text are computed here from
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


STAT_LABELS = {
    "en": {"spx": "S&amp;P 500", "stoxx": "STOXX Europe 600", "ust10": "US 10-year yield", "dxy": "Dollar index (DXY)",
           "brent": "Brent crude", "vix": "VIX", "bp": "bp", "pts": "pts"},
    "ro": {"spx": "S&amp;P 500", "stoxx": "STOXX Europe 600", "ust10": "Randament SUA 10 ani", "dxy": "Dolar (indice DXY)",
           "brent": "Petrol Brent", "vix": "VIX", "bp": "pb", "pts": "pct."},
}


def stats(numbers, lang):
    a, L = numbers["assets"], STAT_LABELS[lang]
    pct = lambda s: fmt(a[s]["week_pct"], 1, lang, sign=True) + "%"
    t10 = numbers["treasury"]["10 Yr"]
    vix_pts = a["^VIX"]["close"] - a["^VIX"]["prev_close"]
    brent = fmt(a["BZ=F"]["close"], 1, lang)
    up = lambda s: a[s]["week_pct"] > 0
    return [
        {"label": L["spx"], "value": fmt(a["^GSPC"]["close"], 0, lang), "delta": pct("^GSPC"), "up": up("^GSPC")},
        {"label": L["stoxx"], "value": fmt(a["^STOXX"]["close"], 1, lang), "delta": pct("^STOXX"), "up": up("^STOXX")},
        {"label": L["ust10"], "value": fmt(t10["level"], 2, lang) + "%",
         "delta": fmt(t10["change_bp"], 0, lang, sign=True) + " " + L["bp"], "up": t10["change_bp"] > 0},
        {"label": L["dxy"], "value": fmt(a["DX-Y.NYB"]["close"], 1, lang), "delta": pct("DX-Y.NYB"), "up": up("DX-Y.NYB")},
        {"label": L["brent"], "value": ("$" + brent) if lang == "en" else (brent + " $"), "delta": pct("BZ=F"), "up": up("BZ=F")},
        {"label": L["vix"], "value": fmt(a["^VIX"]["close"], 1, lang),
         "delta": fmt(vix_pts, 1, lang, sign=True) + " " + L["pts"], "up": vix_pts > 0},
    ]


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
        "brent_close": fmt(a["BZ=F"]["close"], 0, lang),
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


# ---------- chart: two stacked panels sharing the time axis (never a dual axis) ----------

def load_intraday(edition_dir, symbol):
    rows = []
    with open(os.path.join(edition_dir, "data", "intraday.csv")) as f:
        for r in csv.DictReader(f):
            if r["symbol"] != symbol:
                continue
            start = dt.datetime.strptime(r["bar_start_utc"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc)
            rows.append((start.astimezone(NY), float(r["open"]), float(r["close"])))
    return rows


def day_points(rows, day, open_h, close_h):
    """(hour of day in New York, value) for one session: first bar's open, then each bar's close."""
    pts = []
    for start, o, c in rows:
        if start.date() != day:
            continue
        h = start.hour + start.minute / 60
        if h < open_h - 1e-9 or h > close_h + 1e-9:
            continue
        if not pts:
            pts.append((h, o))
        pts.append((min(h + 0.5, close_h), c))
    return pts


def chart_svg(edition_dir, numbers, c, lang):
    W, H = 660, int(c.get("layout", {}).get("chart_height", 282))
    x0, x1 = 56, 594                      # plot area, left and right
    room = H - 26 - 36 - 28               # minus top labels, day labels and the gap between panels
    p1 = (26, 26 + round(room * 0.6))     # S&P 500 panel, top and bottom
    p2 = (p1[1] + 28, H - 36)             # 10-year yield panel
    fri = dt.date.fromisoformat(numbers["week_end_close"])
    days = [fri - dt.timedelta(days=4 - i) for i in range(5)]
    h0, h1 = 8.0, 16.0                    # New York hours shown for every day
    seg = (x1 - x0) / 5
    pad = 5

    def x(day_i, hour):
        return x0 + day_i * seg + pad + (hour - h0) / (h1 - h0) * (seg - 2 * pad)

    spx = load_intraday(edition_dir, "^GSPC")
    tnx = load_intraday(edition_dir, "^TNX")
    s1 = [day_points(spx, d, 9.5, 16.0) for d in days]
    s2 = [day_points(tnx, d, 8.0, 16.0) for d in days]

    def scale(series, top, bottom, ticks):
        vals = [v for day in series for _, v in day] + ticks
        lo, hi = min(vals), max(vals)
        m = (hi - lo) * 0.08
        lo, hi = lo - m, hi + m
        return lambda v: bottom - (v - lo) / (hi - lo) * (bottom - top)

    t1, t2 = c["chart"]["ticks_spx"], c["chart"]["ticks_yield"]
    y1, y2 = scale(s1, *p1, t1), scale(s2, *p2, t2)
    ink3, line, navy, blue, acc = "#6A6A6A", "#E3E7EB", "#102D43", "#1060D0", "#F5871E"
    surface = "#FFFFFF"                   # the card the chart sits on
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{c["chart"]["title"]}" '
         f'font-family="Geist, Arial, sans-serif" font-size="16">']

    # day columns and labels
    for i, d in enumerate(days):
        if i:
            xx = x0 + i * seg
            o.append(f'<line x1="{xx:.1f}" y1="{p1[0]}" x2="{xx:.1f}" y2="{p2[1]}" stroke="{line}" stroke-width="1"/>')
        o.append(f'<text x="{x0 + (i + .5) * seg:.1f}" y="{p2[1] + 22}" text-anchor="middle" fill="{ink3}">'
                 f'{c["chart"]["day_labels"][i]}</text>')

    # horizontal grid and y ticks
    for ticks, yy, dec in ((t1, y1, 0), (t2, y2, 2)):
        for t in ticks:
            o.append(f'<line x1="{x0}" y1="{yy(t):.1f}" x2="{x1}" y2="{yy(t):.1f}" stroke="{line}" stroke-width="1"/>')
            o.append(f'<text x="{x0 - 7}" y="{yy(t) + 5:.1f}" text-anchor="end" fill="{ink3}">{fmt(t, dec, lang)}</text>')

    # panel names
    o.append(f'<text x="{x0 + 4}" y="{p1[0] - 8}" fill="{navy}" font-weight="600">{c["chart"]["panel_spx"]}</text>')
    o.append(f'<text x="{x0 + 4}" y="{p2[0] - 8}" fill="{navy}" font-weight="600">{c["chart"]["panel_yield"]}</text>')

    # events: dashed reference lines through both panels, labelled once at the top
    for ev in c["chart"]["events"]:
        t = dt.datetime.strptime(ev["utc"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc).astimezone(NY)
        xi = x(days.index(t.date()), t.hour + t.minute / 60)
        o.append(f'<line x1="{xi:.1f}" y1="{p1[0] - 2}" x2="{xi:.1f}" y2="{p2[1]}" stroke="#4A5560" stroke-width="1.5" '
                 f'stroke-dasharray="6 4"/>')
        o.append(f'<circle cx="{xi:.1f}" cy="{p1[0] - 2}" r="3.5" fill="{acc}"/>')
        anchor = ev.get("anchor", "end")
        dx = -8 if anchor == "end" else 8
        o.append(f'<text x="{xi + dx:.1f}" y="{p1[0] - 8}" text-anchor="{anchor}" fill="#4A5560">{ev["label"]}</text>')

    # the two lines, one path per session so nights are gaps
    for series, yy, color in ((s1, y1, blue), (s2, y2, navy)):
        for i, pts in enumerate(series):
            if not pts:
                continue
            d = " ".join(("M" if k == 0 else "L") + f"{x(i, h):.1f},{yy(v):.1f}" for k, (h, v) in enumerate(pts))
            o.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>')
        h, v = series[-1][-1]
        o.append(f'<circle cx="{x(4, h):.1f}" cy="{yy(v):.1f}" r="4.5" fill="{color}" stroke="{surface}" stroke-width="2"/>')

    # end values come from the daily closes, the same figures as the stat row
    spx_close = numbers["assets"]["^GSPC"]["close"]
    ust = numbers["treasury"]["10 Yr"]["level"]
    o.append(f'<text x="{x1 + 7}" y="{y1(s1[-1][-1][1]) + 5:.1f}" fill="{navy}" font-weight="600">{fmt(spx_close, 0, lang)}</text>')
    o.append(f'<text x="{x1 + 7}" y="{y2(s2[-1][-1][1]) + 5:.1f}" fill="{navy}" font-weight="600">{fmt(ust, 2, lang)}%</text>')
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
        lang=lang, c=c, scale=float(c.get("layout", {}).get("type_scale", 1)), stats=stats(numbers, lang), chart_svg=chart_svg(edition_dir, numbers, c, lang),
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
