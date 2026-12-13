#!/usr/bin/env python3
"""Build an edition: content + saved data -> one A4 page (HTML, then PDF).

    python3 scripts/build.py editions/2026-12-14            # every content.<lang>.json found
    python3 scripts/build.py editions/2026-12-14 ro

Reads   <edition>/content.<lang>.json, <edition>/data/numbers.json, <edition>/data/sentiment.json,
        <edition>/data/sentiment_index.json (scripts/sentiment_index.py)
Writes  <edition>/build/market-outlook-<date>-<lang>.html
        <edition>/market-outlook-<date>-<lang>.pdf   (through scripts/render.mjs, Chromium)

The charts and the {name} figures of the text are computed here from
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

def figures(numbers, lang, series=()):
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
    d10 = numbers["treasury"].get("daily_10y", {})        # the 10-year the day before and the day of the midweek decision
    tue, wed = ((fri - dt.timedelta(days=n)).isoformat() for n in (3, 2))
    if tue in d10 and wed in d10:
        f["ust10_tue"], f["ust10_wed"] = (fmt(d10[k], 2, lang) + "%" for k in (tue, wed))
    vix = a.get("^VIX", {}).get("days", {})                # the VIX the day before the fall and on the day
    if wed in vix and thu in vix:
        f["vix_wed"], f["vix_thu"] = (fmt(vix[k]["close"], 1, lang) for k in (wed, thu))
    if series:                                            # the lowest close after the high of the chart's period, against that high
        closes = [v for _, v in series]
        ih = closes.index(max(closes))
        f["spx_trough_abs"] = fmt(abs(min(closes[ih:]) / closes[ih] - 1) * 100, 1, lang) + "%"
    rec = numbers.get("facts", {}).get("spx_record_close")
    if rec:                                               # how far the index closed below its record close
        f["spx_dd_abs"] = fmt(abs(rec["drawdown_pct"]), 1, lang) + "%"
    s = numbers.get("sentiment")
    if s:                                                 # the week's investor sentiment reading (data/sentiment.json)
        for k in ("bull", "neutral", "bear"):
            f["sent_" + k] = fmt(s[k], 1, lang) + "%"
            f["sent_" + k + "_avg"] = fmt(s["historical_average"][k], 1, lang) + "%"
        f["sent_bear0"] = fmt(s["bear"], 0, lang) + "%"
        f["sent_bear_4w0"] = fmt(s["four_weeks_ago"]["bear"], 0, lang) + "%"
    si = numbers.get("sentiment_index")
    if si:                                                # the EconoBeats Sentiment Index (data/sentiment_index.json)
        f["si"] = fmt(si["score"], 0, lang)
        f["si_week"] = fmt(si["week_ago"]["score"], 0, lang)
        f["si_low"] = fmt(si["low_6m"]["score"], 0, lang)
    for sym in ("NBIS", "CRWV", "VRT", "MU", "ORCL", "NVDA", "CAT", "AVGO", "META"):
        if sym in a:
            f[sym.lower() + "_w"] = pct(a[sym]["week_pct"])
            f[sym.lower() + "_w_abs"] = fmt(abs(a[sym]["week_pct"]), 0, lang) + "%"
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


# ---------- charts: one bar per day or per name, the value written on each bar ----------

COL_MM = 93   # width of a body column: (210 − 2 × 9 side − 6 gap) / 2, as in template/edition.css
LIGHT = {"ink": "#16181C", "ink2": "#5A6069", "bar": "#1060D0", "zero": "#C9CDD3"}
ACC = "#FF6A00"


def bars_svg(vals, labels, lang, caption, width_mm, height, theme, highlight=None, notes=()):
    """Vertical bars from a zero line, no grid. `highlight` is the index of the orange bar, if any.
    Text is drawn at the page's text size (--sm, 9.6 pt) for a figure `width_mm` wide."""
    W, H, n = 660, int(height), len(vals)
    fs = round(9.6 * W / (width_mm / 25.4 * 72), 1)
    top = 96 if notes else fs + 16                        # room for a note, or just for a value above a bar
    bottom = H - (2.2 * fs + 22)                          # room for a value below a bar and for the names
    vmax, vmin = max(max(vals), 0.0), min(min(vals), 0.0)
    y = lambda v: top + (vmax - v) / (vmax - vmin) * (bottom - top)
    seg, bw = W / n, 84
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{caption}" '
         f'font-family="Geist, Arial, sans-serif">']
    o.append(f'<line x1="0" y1="{y(0):.1f}" x2="{W}" y2="{y(0):.1f}" stroke="{theme["zero"]}" stroke-width="1.5"/>')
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
        o.append(f'<path d="{d}" fill="{ACC if i == highlight else theme["bar"]}"/>')
        label = fmt(v, 1, lang, sign=round(abs(v), 1) > 0) + "%"   # a bar that did not move reads 0.0%, without a sign
        ly = (yy - 12) if v >= 0 else (yy + h + fs + 7)
        o.append(f'<text x="{cx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{theme["ink"]}">{label}</text>')
        o.append(f'<text x="{cx:.1f}" y="{H - 10}" text-anchor="middle" font-size="{fs}" fill="{theme["ink2"]}">{labels[i]}</text>')
    for note in notes:                                    # a short remark above one bar, on one or two lines
        cx = seg * (note["day"] + .5)
        for k, line in enumerate(note["text"].split("|")):
            o.append(f'<text x="{cx:.1f}" y="{30 + k * 28}" text-anchor="middle" font-size="{fs}" fill="{theme["ink"]}">{line}</text>')
    o.append("</svg>")
    return "\n".join(o)


def rows_svg(vals, labels, lang, caption, width_mm, theme, dark=()):
    """Ranked horizontal bars from a zero line: one row per name, the name on the left, the value at the end
    of its bar. `dark` holds the indexes drawn in black (the index the names are compared with).
    Text is drawn at the page's text size (--sm, 9.6 pt) for a figure `width_mm` wide."""
    W, n = 660, len(vals)
    fs = round(9.6 * W / (width_mm / 25.4 * 72), 1)
    row, bh = round(fs * 1.5), round(fs * .74)
    H = n * row + 6
    names = max(len(x.replace("&amp;", "&")) for x in labels) * fs * .56 + 14   # room for the longest name
    room = 6 * fs * .62 + 12                              # room for a value such as −17.1% beyond a bar end
    vmax, vmin = max(max(vals), 0.0), min(min(vals), 0.0)
    x = lambda v: names + room + (v - vmin) / (vmax - vmin) * (W - names - 2 * room)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{caption}" '
         f'font-family="Geist, Arial, sans-serif">']
    o.append(f'<line x1="{x(0):.1f}" y1="0" x2="{x(0):.1f}" y2="{H}" stroke="{theme["zero"]}" stroke-width="1.5"/>')
    for i, v in enumerate(vals):
        cy = 3 + row * (i + .5)
        w = max(abs(x(v) - x(0)), 3)
        r = min(5, w / 2)
        y0 = cy - bh / 2
        # square at the zero line, rounded at the data end
        if v >= 0:
            d = f"M{x(0):.1f},{y0:.1f} h{w - r:.1f} q{r},0 {r},{r} v{bh - 2 * r:.1f} q0,{r} {-r},{r} h{-(w - r):.1f} z"
        else:
            d = f"M{x(0):.1f},{y0:.1f} h{-(w - r):.1f} q{-r},0 {-r},{r} v{bh - 2 * r:.1f} q0,{r} {r},{r} h{w - r:.1f} z"
        o.append(f'<path d="{d}" fill="{theme["ink"] if i in dark else theme["bar"]}"/>')
        label = fmt(v, 1, lang, sign=round(abs(v), 1) > 0) + "%"
        ty = cy + fs * .35
        lx, anchor = (x(0) + w + 8, "start") if v >= 0 else (x(0) - w - 8, "end")
        o.append(f'<text x="{lx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{theme["ink"]}">{label}</text>')
        o.append(f'<text x="0" y="{ty:.1f}" font-size="{fs}" fill="{theme["ink2"]}">{labels[i]}</text>')
    o.append("</svg>")
    return "\n".join(o)


MONTHS = {"ro": ["ian.", "feb.", "mar.", "apr.", "mai", "iun.", "iul.", "aug.", "sept.", "oct.", "nov.", "dec."],
          "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]}


def line_svg(dates, closes, week_from, lang, caption, width_mm, height, theme, high_word):
    """One line of daily closes. The highest close and the last close are named on the chart; the part of the
    line from `week_from` (the close the week is measured from) to the end is orange. Months along the bottom.
    Text is drawn at the page's text size (--sm, 9.6 pt) for a figure `width_mm` wide."""
    W, H, n = 660, int(height), len(closes)
    fs = round(9.6 * W / (width_mm / 25.4 * 72), 1)
    left, right = 4, 5 * fs * .6 + 22                     # room on the right for the last close, e.g. 7,066
    top, bottom = fs + 22, H - (fs + 16)                  # room above for the name of the high, below for the months
    lo, hi = min(closes), max(closes)
    x = lambda i: left + i / (n - 1) * (W - left - right)
    y = lambda v: top + (hi - v) / (hi - lo) * (bottom - top - 8)
    pts = [(x(i), y(v)) for i, v in enumerate(closes)]
    path = lambda pp: "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pp)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{caption}" '
         f'font-family="Geist, Arial, sans-serif">']
    o.append(f'<line x1="0" y1="{bottom:.1f}" x2="{W - right:.1f}" y2="{bottom:.1f}" stroke="{theme["zero"]}" stroke-width="1.5"/>')
    seen = set()
    for i, d in enumerate(dates):                         # a month's name where the month starts
        m = d[:7]
        if m in seen:
            continue
        seen.add(m)
        if i == 0 and int(d[8:]) > 10:                    # the window starts late in a month: no room for its name
            continue
        o.append(f'<text x="{x(i):.1f}" y="{H - 6}" font-size="{fs}" fill="{theme["ink2"]}">{MONTHS[lang][int(d[5:7]) - 1]}</text>')
    k = dates.index(week_from)
    stroke = 'fill="none" stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round"'
    o.append(f'<path d="{path(pts[:k + 1])}" stroke="{theme["bar"]}" {stroke}/>')
    o.append(f'<path d="{path(pts[k:])}" stroke="{ACC}" {stroke}/>')
    ih = closes.index(hi)                                 # the high: a dot and its name above it
    hx, hy = pts[ih]
    o.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="6.5" fill="{theme["ink"]}" stroke="#fff" stroke-width="3"/>')
    o.append(f'<text x="{hx:.1f}" y="{hy - 14:.1f}" text-anchor="middle" font-size="{fs}" fill="{theme["ink"]}">'
             f'{high_word} <tspan font-weight="600">{fmt(hi, 0, lang)}</tspan></text>')
    ex, ey = pts[-1]                                      # the last close: an orange dot and the level beside it
    o.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="6.5" fill="{ACC}" stroke="#fff" stroke-width="3"/>')
    o.append(f'<text x="{ex + 13:.1f}" y="{ey + fs * .35:.1f}" font-size="{fs}" font-weight="600" fill="{theme["ink"]}">{fmt(closes[-1], 0, lang)}</text>')
    o.append("</svg>")
    return "\n".join(o)


def sentiment_svg(idx, t, lang, width_mm, theme):
    """The EconoBeats Sentiment Index (data/sentiment_index.json): the score, its state, a scale from fear to
    euphoria with this week's reading (orange) and last week's (ring), and the five measures it averages,
    each a dot on its own scale. `t` holds the words: of, states, week_ago, measures."""
    W = 660
    mm = W / width_mm
    fs = round(9.6 * mm * 25.4 / 72, 1)                   # --sm, as in the index chart
    big, mid = round(22.6 * mm * 25.4 / 72, 1), round(12.6 * mm * 25.4 / 72, 1)
    ink, ink2 = theme["ink"], theme["ink2"]
    zones = [("fear", 0, 25, "#16181C"), ("caution", 25, 50, "#A3A8B0"), ("optimism", 50, 75, "#8DB6EC"), ("euphoria", 75, 100, theme["bar"])]
    score, week = idx["score"], idx["week_ago"]["score"]
    x = lambda v: v / 100 * W
    o = []
    # the score and its state
    y0 = big * .78
    num = fmt(score, 0, lang)
    nx = len(num) * big * .6 + 8                          # where the big number ends
    o.append(f'<text x="0" y="{y0:.1f}" font-size="{big}" font-weight="600" fill="{ink}">{num}</text>')
    o.append(f'<text x="{nx:.1f}" y="{y0:.1f}" font-size="{fs}" fill="{ink2}">{t["of"]}</text>')
    rx = nx + len(t["of"]) * fs * .52 + 44                # last week's reading: the ring of the scale, then the words
    o.append(f'<circle cx="{rx:.1f}" cy="{y0 - fs * .33:.1f}" r="8" fill="#fff" stroke="{ink}" stroke-width="3.5"/>')
    o.append(f'<text x="{rx + 16:.1f}" y="{y0:.1f}" font-size="{fs}" fill="{ink2}">'
             f'<tspan font-weight="600" fill="{ink}">{fmt(week, 0, lang)}</tspan> {t["week_ago"]}</text>')
    tag = t["states"][idx["state"]]
    tw = len(tag) * mid * .6 + 40
    th = mid * 1.55
    o.append(f'<path d="M{W - tw + th / 2:.1f},{y0 - th + 6:.1f} h{tw - th / 2 - 8:.1f} a8,8 0 0 1 8,8 v{th - 16:.1f} a8,8 0 0 1 -8,8 h-{tw - th / 2 - 8:.1f} '
             f'l-{th / 2:.1f},-{th / 2:.1f} z" fill="{zones[[z[0] for z in zones].index(idx["state"])][3]}"/>')
    o.append(f'<text x="{W - tw / 2 + th / 4:.1f}" y="{y0 - th / 2 + 6 + mid * .35:.1f}" text-anchor="middle" font-size="{mid}" font-weight="600" fill="#fff">{tag}</text>')
    # the scale: four zones, a 3-unit gap between them, rounded outer ends
    sy, sh = y0 + 26, 22
    o.append(f'<clipPath id="si-clip"><rect x="0" y="{sy:.1f}" width="{W}" height="{sh}" rx="{sh / 2}"/></clipPath>')
    for name, a, b, col in zones:
        o.append(f'<rect x="{x(a) + (1.5 if a else 0):.1f}" y="{sy:.1f}" width="{x(b) - x(a) - (1.5 if a else 0) - (1.5 if b < 100 else 0):.1f}" height="{sh}" fill="{col}" clip-path="url(#si-clip)"/>')
        o.append(f'<text x="{(x(a) + x(b)) / 2:.1f}" y="{sy + sh + fs * 1.15:.1f}" text-anchor="middle" font-size="{fs}" '
                 f'font-weight="{600 if name == idx["state"] else 400}" fill="{ink if name == idx["state"] else ink2}">{t["states"][name]}</text>')
    wx = x(week)                                          # last week: a ring on the scale, named above it
    o.append(f'<circle cx="{wx:.1f}" cy="{sy + sh / 2:.1f}" r="9" fill="#fff" stroke="{ink}" stroke-width="3.5"/>')
    cx = min(max(x(score), 15), W - 15)                   # this week: the orange dot
    o.append(f'<circle cx="{cx:.1f}" cy="{sy + sh / 2:.1f}" r="13" fill="{ACC}" stroke="#fff" stroke-width="4"/>')
    # the five measures: a name and a dot on a track, all on the same 0-100 scale
    my = sy + sh + fs * 1.15 + fs * 1.1
    names = t["measures"]
    gap = 18
    cw = (W - gap * (len(names) - 1)) / len(names)
    for i, (key, name) in enumerate(zip(["trend", "protection", "breadth", "haven", "credit"], names)):
        x0 = i * (cw + gap)
        o.append(f'<text x="{x0:.1f}" y="{my + fs * .8:.1f}" font-size="{fs}" fill="{ink2}">{name}</text>')
        ty = my + fs * .8 + 16
        o.append(f'<rect x="{x0:.1f}" y="{ty:.1f}" width="{cw:.1f}" height="8" rx="4" fill="#E3E6EA"/>')
        dx = x0 + min(max(idx["measures"][key] / 100 * cw, 8), cw - 8)
        o.append(f'<circle cx="{dx:.1f}" cy="{ty + 4:.1f}" r="8" fill="{ACC}" stroke="#fff" stroke-width="3"/>')
    H = round(my + fs * .8 + 16 + 8 + 10)
    label = f'{t["label"]}: {num} {t["of"]}, {tag}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{label}" '
            f'font-family="Geist, Arial, sans-serif">' + "\n".join(o) + "</svg>")


def index_series(edition_dir, numbers, months=6):
    """The S&P 500's daily closes over the last `months` months, up to the close the edition's prices run to."""
    end = dt.date.fromisoformat(numbers["week_end_close"])
    start = (end - dt.timedelta(days=round(30.5 * months))).isoformat()
    return [(r["date"], float(r["close"])) for r in csv.DictReader(open(os.path.join(edition_dir, "data", "daily.csv")))
            if r["symbol"] == "^GSPC" and start <= r["date"] <= end.isoformat()]


def index_chart(edition_dir, numbers, c, lang):
    """Market Pulse, in every edition: the S&P 500's daily closes over the last months, with the last high and the
    last close named and the week the edition is about in orange."""
    ch = c["chart"]
    rows = index_series(edition_dir, numbers, ch.get("months", 6))
    return line_svg([d for d, _ in rows], [v for _, v in rows], numbers["week_start_close"], lang, ch["caption"], COL_MM,
                    c.get("layout", {}).get("chart_height", 300), LIGHT, ch["high_word"])


def days_chart(numbers, c, lang):
    """The S&P 500's change on each day of the week; the day the edition is about is orange.
    Used when the content's chart has no "kind": "line" (the edition then shows the days, not the months)."""
    fri = dt.date.fromisoformat(numbers["week_end_close"])
    days = [(fri - dt.timedelta(days=4 - i)).isoformat() for i in range(5)]
    vals = [numbers["assets"]["^GSPC"]["days"][d]["pct"] for d in days]
    ch = c["chart"]
    return bars_svg(vals, ch["day_labels"], lang, ch["caption"], COL_MM, c.get("layout", {}).get("chart_height", 330), LIGHT,
                    highlight=ch.get("highlight", 3), notes=ch.get("notes", ()))


def week_chart(numbers, c, lang):
    """Market Pulse: the change over the whole week of the index and of the names the edition talks about,
    ranked from the largest gain to the largest fall; the index is the black bar."""
    ch = c["week_chart"]
    rows = sorted(zip(ch["symbols"], ch["labels"]), key=lambda r: -numbers["assets"][r[0]]["week_pct"])
    vals = [numbers["assets"][sym]["week_pct"] for sym, _ in rows]
    dark = [i for i, (sym, _) in enumerate(rows) if sym.startswith("^")]
    return rows_svg(vals, [lab for _, lab in rows], lang, ch["caption"], COL_MM, LIGHT, dark=dark)


# ---------- build ----------

def build(edition_dir, lang):
    edition_dir = os.path.abspath(edition_dir)
    date = os.path.basename(edition_dir)
    numbers = json.load(open(os.path.join(edition_dir, "data", "numbers.json")))
    sent_path = os.path.join(edition_dir, "data", "sentiment.json")
    numbers["sentiment"] = json.load(open(sent_path)) if os.path.exists(sent_path) else None
    si_path = os.path.join(edition_dir, "data", "sentiment_index.json")
    numbers["sentiment_index"] = json.load(open(si_path)) if os.path.exists(si_path) else None
    raw = json.load(open(os.path.join(edition_dir, f"content.{lang}.json")))
    c = fill(raw, figures(numbers, lang, index_series(edition_dir, numbers, raw["chart"].get("months", 6))))
    env = Environment(loader=FileSystemLoader(os.path.join(ROOT, "template")), autoescape=False,
                      trim_blocks=True, lstrip_blocks=True)
    out_dir = os.path.join(edition_dir, "build")
    os.makedirs(out_dir, exist_ok=True)
    rel = os.path.relpath(ROOT, out_dir)
    html = env.get_template("edition.html.j2").render(
        lang=lang, c=c, chart_svg=(index_chart(edition_dir, numbers, c, lang) if c["chart"].get("kind") == "line" else days_chart(numbers, c, lang)), week_svg=(week_chart(numbers, c, lang) if c.get("week_chart") else ""), sent=numbers["sentiment"],
        sent_svg=(sentiment_svg(numbers["sentiment_index"], c["sentiment"]["index"], lang, COL_MM, LIGHT)
                  if numbers["sentiment_index"] and c["sentiment"].get("index") else ""),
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
