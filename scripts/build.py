#!/usr/bin/env python3
"""Build an edition: content + saved data -> one A4 page (HTML, then PDF).

    python3 scripts/build.py editions/2026-12-14            # every content.<lang>.json found
    python3 scripts/build.py editions/2026-12-14 ro
    python3 scripts/build.py updates/2026-12-22             # a mid-week Market Update (WORKFLOW.md, step 10)

Reads   <edition>/content.<lang>.json, <edition>/data/numbers.json, <edition>/data/sentiment.json,
        <edition>/data/sentiment_index.json (scripts/sentiment_index.py) and, when the edition has one,
        <edition>/data/rally_study.json (scripts/rally_study.py)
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
        g = si["analysis"]["words_minus_prices"]         # how often prices and words stood this far apart, and how it ended
        f["si_gap_cases"] = str(g["episodes_with_21d_known"])
        f["si_gap_narrowed"] = str(g["gap_narrower_after_21d"])
        f["si_gap_by_prices"] = str(g["closed_mostly_by_prices_rising"])
        f["si_gap_by_words"] = str(g["gap_narrower_after_21d"] - g["closed_mostly_by_prices_rising"])
    if si and si["analysis"].get("options_minus_prices"):  # protection cheap while prices are weak: how it ended before
        o = si["analysis"]["options_minus_prices"]
        f["si_op_cases"], f["si_op_narrowed"] = str(o["episodes_with_21d_known"]), str(o["gap_narrower_after_21d"])
        f["si_op_by_prices"], f["si_op_spx_up"] = str(o["closed_mostly_by_prices_rising"]), str(o["spx_higher_after_21d"])
    for sym in ("NBIS", "CRWV", "VRT", "MU", "ORCL", "NVDA", "CAT", "AVGO", "META"):
        if sym in a:
            f[sym.lower() + "_w"] = pct(a[sym]["week_pct"])
            f[sym.lower() + "_w_abs"] = fmt(abs(a[sym]["week_pct"]), 0, lang) + "%"
            f[sym.lower() + "_ytd"] = pct(a[sym]["ytd_pct"])
            for day, r in a[sym]["days"].items():        # one day's move: {mu_fri_abs}, {nvda_thu_abs}
                wd = ("mon", "tue", "wed", "thu", "fri")[dt.date.fromisoformat(day).weekday()]
                f["%s_%s_abs" % (sym.lower(), wd)] = fmt(abs(r["pct"]), 0, lang) + "%"
                f["%s_%s_abs1" % (sym.lower(), wd)] = fmt(abs(r["pct"]), 1, lang) + "%"
    for sym in ("XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB", "XLRE", "XLC", "RSP"):
        if sym in a:                                      # sector funds and the equal-weight index, on the week
            f[sym.lower() + "_w_abs"] = fmt(abs(a[sym]["week_pct"]), 1, lang) + "%"
    f["spx_week_abs"] = fmt(abs(a["^GSPC"]["week_pct"]), 1, lang) + "%"
    f["spx_ytd_abs"] = fmt(abs(a["^GSPC"]["ytd_pct"]), 1, lang) + "%"
    f["ust10_bp"] = str(abs(t10["change_bp"]))
    facts = numbers.get("facts", {})
    if facts.get("spx_week_low"):                         # the week's lowest close and the rise from it
        f["spx_low_dd_abs"] = fmt(abs(facts["spx_week_low"]["below_record_pct"]), 1, lang) + "%"
        f["spx_from_low_abs"] = fmt(abs(facts["spx_week_low"]["to_week_close_pct"]), 1, lang) + "%"
    if facts.get("spx_last3_sessions"):
        f["spx_3d_abs"] = fmt(abs(facts["spx_last3_sessions"]["pct"]), 1, lang) + "%"
    if facts.get("ust10_on_spx_record_day"):
        f["ust10_record_day"] = fmt(facts["ust10_on_spx_record_day"]["level"], 1, lang) + "%"
    if facts.get("fed_next_meeting"):                     # the futures-implied chance of a 25-point move at the next meeting
        f["fed_hike_pct"] = "%d%%" % facts["fed_next_meeting"]["hike_25bp_pct"]
        if facts["fed_next_meeting"].get("hike_25bp_pct_week_ago") is not None:
            f["fed_hike_pct_prev"] = "%d%%" % facts["fed_next_meeting"]["hike_25bp_pct_week_ago"]
    if si:                                                # what stands behind the index, for the analysis under it
        i = si["inputs"]
        f["si_vix"] = fmt(i["vix"], 1, lang)
        f["si_sectors_up"] = str(round(i["sector_funds_above_50d_avg_share"] * 11))
        st, al = si["analysis"]["after_each_state"].get(si["state"]), si["analysis"]["all_days"]
        if st:                                            # the month after days in today's state, against the month after any day
            f["si_state_up21"], f["si_all_up21"] = "%d%%" % st["after_21d"]["higher_pct"], "%d%%" % al["after_21d"]["higher_pct"]
            f["si_state_vol"] = fmt(st["next_month_volatility_pct"], 0, lang) + "%"
            f["si_all_vol"] = fmt(al["next_month_volatility_pct"], 0, lang) + "%"
        f["si_spx_vs_avg_abs"] = fmt(abs(i["spx_vs_125d_avg_pct"]), 1, lang) + "%"
    if s:
        f["sent_bull1"], f["sent_bear1"] = (fmt(s[k], 1, lang) + "%" for k in ("bull", "bear"))
    if "BZ=F" in a:
        f["brent_w_abs0"] = fmt(abs(a["BZ=F"]["week_pct"]), 0, lang) + "%"
    if facts.get("spx_week_low"):
        f["spx_low_level"] = fmt(facts["spx_week_low"]["level"], 0, lang)
    ss = numbers.get("santa_study")
    if ss:                                                # the year-end window counted since 1950 (data/santa_study.json)
        fy, wy = ss["after_a_failed_window"]["year"], ss["after_a_window_that_rose"]["year"]
        f.update({"ss_n": str(ss["windows_counted"]), "ss_up": str(ss["ended_higher"]), "ss_down": str(ss["ended_lower"]),
                  "ss_mean": fmt(ss["mean_pct"], 2, lang) + "%", "ss_any_up": "%d%%" % ss["any_7_sessions"]["higher_pct"],
                  "ss_any_mean": fmt(ss["any_7_sessions"]["mean_pct"], 2, lang) + "%",
                  "ss_fail_years": str(fy["cases"]), "ss_fail_up": str(fy["higher"]), "ss_fail_med": fmt(fy["median_pct"], 1, lang) + "%",
                  "ss_fail_bad": str(fy["lower_by_10pct_or_more"]),
                  "ss_fail_mean": fmt(fy["mean_pct"], 1, lang) + "%", "ss_ok_mean": fmt(wy["mean_pct"], 1, lang) + "%",
                  "ss_ok_years": str(wy["cases"]), "ss_ok_up": str(wy["higher"]), "ss_ok_med": fmt(wy["median_pct"], 1, lang) + "%",
                  "ss_ok_bad": str(wy["lower_by_10pct_or_more"]),
                  "ss_fail_q_n": str(ss["after_a_failed_window"]["next_63_sessions"]["cases"]),
                  "ss_fail_q_up": str(ss["after_a_failed_window"]["next_63_sessions"]["higher"]),
                  "ss_ok_q_n": str(ss["after_a_window_that_rose"]["next_63_sessions"]["cases"]),
                  "ss_ok_q_up": str(ss["after_a_window_that_rose"]["next_63_sessions"]["higher"]),
                  "ss_run": str(ss["failures_in_a_row_now"]), "ss_10_mean": fmt(ss["last_10_windows"]["mean_pct"], 2, lang) + "%",
                  "ss_10_up": str(ss["last_10_windows"]["ended_higher"])})
        for w in ss["failed_windows"]:                    # the year after each failed window: {ss_y2008_abs}, {ss_y2024_abs}
            if w.get("year_after_pct") is not None:
                f["ss_y%d_abs" % (int(w["window"][:4]) + 1)] = fmt(abs(w["year_after_pct"]), 1, lang) + "%"
        if ss.get("current"):
            f["ss_base"] = fmt(ss["current"]["base_close"], 0, lang)
            f["ss_so_far_abs"] = fmt(abs(ss["current"]["so_far_pct"]), 1, lang) + "%"
    rs = numbers.get("rally_study")
    if rs:                                                # what followed rallies this large (data/rally_study.json)
        f["rs_n"], f["rs_after_fall"] = str(rs["earlier_episodes"]), str(rs["after_a_fall_of_10pct_or_more"])
        f["rs_held3"], f["rs_up6"] = str(rs["low_held_3_months"]), str(rs["higher_after_6_months"])
        f["rs_shallow_n"] = str(rs["fall_shallower_than_20pct"]["episodes"])
        f["rs_shallow_held3"] = str(rs["fall_shallower_than_20pct"]["low_held_3_months"])
        f["rs_crisis_broken"] = str(rs["crisis_2008_2009"]["low_broken"])
        past = [e for e in rs["episodes"] if e["after_126_pct"] is not None]
        if past:                                          # the most recent earlier rally, six months on
            f["rs_last_up6_abs"] = fmt(abs(past[-1]["after_126_pct"]), 0, lang) + "%"
        for sym, v in rs["leaders"]["assets"].items():    # {nvda_from_low_abs}, {rsp_since_record_abs}
            k = sym.lower().lstrip("^")
            for name, key, dec in (("from_low", "from_week_low_pct", 0), ("since_record", "since_spx_record_pct", 0)):
                if v[key] is not None:
                    f["%s_%s_abs" % (k, name)] = fmt(abs(v[key]), 1 if abs(v[key]) < 5 else dec, lang) + "%"
    return f


UPDATE_NAMES = {"^GSPC": "spx", "^IXIC": "nasdaq", "^RUT": "russell", "^VIX": "vix", "BZ=F": "brent", "DX-Y.NYB": "dxy",
                "GC=F": "gold", "BTC-USD": "btc"}


def update_figures(numbers, lang):
    """Figures of a mid-week update (data/numbers.json written by scripts/update_check.py): the day the update is
    about, and the days since the Friday before it. For every asset: {x_close}, {x_day} (signed), {x_day_abs},
    {x_since_abs} (since Friday's close); x is the lower-case symbol, or the short name in UPDATE_NAMES."""
    u, a, facts = numbers["update"], numbers["assets"], numbers["facts"]
    pct1 = lambda v: fmt(abs(v), 1 if abs(v) < 5 else 0, lang) + "%"
    f = {}
    for sym, d in u["day"].items():
        k = UPDATE_NAMES.get(sym, sym.lower())
        if not k.isidentifier():
            continue
        dec = 0 if d["close"] >= 1000 else 2
        f[k + "_close"] = fmt(d["close"], dec, lang)
        f[k + "_close1"] = fmt(d["close"], 1, lang)
        f[k + "_day"] = fmt(d["pct"], 1, lang, sign=True) + "%"
        f[k + "_day_abs"] = fmt(abs(d["pct"]), 1, lang) + "%"   # one decimal, as in the table of the day
        f[k + "_pts"] = fmt(d["diff"], 1, lang, sign=True)
        f[k + "_pts_abs"] = fmt(abs(d["diff"]), 1, lang)
        if sym in a:
            f[k + "_since_abs"] = pct1(a[sym]["week_pct"])
        if "since_spx_record_pct" in d:                   # since the day of the S&P 500's record close
            f[k + "_since_record_abs"] = pct1(d["since_spx_record_pct"])
    pl = u.get("prior_six_month_low")
    if pl:                                                # the day the earlier low was made: its fall and its VIX
        f["prior_low_level"] = fmt(pl["level"], 0, lang)
        f["prior_low_day_abs"] = fmt(abs(pl["day_pct"]), 1, lang) + "%"
        if pl["vix"] is not None:
            f["prior_low_vix1"] = fmt(pl["vix"], 1, lang)
        if pl.get("below_record_pct") is not None:
            f["prior_low_dd_abs"] = fmt(pl["below_record_pct"], 1, lang) + "%"
    rb = u.get("rebound_from_prior_low")
    if rb:                                                # how much has been won back since that low, and the half-way level
        f["rebound_abs"] = fmt(rb["pct"], 1, lang) + "%"
        f["rebound_half"] = fmt(rb["half_level"], 0, lang)
    f["spx_2d_abs"] = fmt(abs(u["spx_two_sessions_pct"]), 1, lang) + "%"
    f["spx_dd_abs"] = fmt(abs(facts["spx_record_close"]["drawdown_pct"]), 1, lang) + "%"
    f["spx_record"] = fmt(facts["spx_record_close"]["level"], 0, lang)
    bp = lambda v: ("+" if v > 0 else MINUS if v < 0 else "") + str(abs(v))
    for tenor, k in (("2 Yr", "ust2"), ("10 Yr", "ust10"), ("30 Yr", "ust30")):
        if tenor in u["yields_day"]:
            y = u["yields_day"][tenor]
            f[k] = fmt(y["level"], 2, lang) + "%"
            f[k + "_prev"] = fmt(y["prev"], 2, lang) + "%"
            f[k + "_bp"] = bp(y["change_bp"])
            f[k + "_bp_abs"] = str(abs(y["change_bp"]))
            f[k + "_pp"] = fmt(y["change_bp"] / 100, 2, lang, sign=True) if y["change_bp"] else fmt(0, 2, lang)
    f["sectors_down"] = str(u["sector_funds_down"])
    if u.get("y10_on_spx_record_day") is not None:        # the 10-year yield on the day of the S&P 500's record close
        f["ust10_record_day"] = fmt(u["y10_on_spx_record_day"], 2, lang) + "%"
    fed = facts.get("fed_next_meeting")
    if fed:                                               # the futures-implied chance of a 25-point move at the next meeting
        f["fed_hike_pct"] = "%d%%" % fed["hike_25bp_pct"]
        if fed.get("hike_25bp_pct_day_before") is not None:
            f["fed_hike_pct_prev"] = "%d%%" % fed["hike_25bp_pct_day_before"]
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


def line_svg(dates, closes, week_from, lang, caption, width_mm, height, theme, high_word, acc=ACC, mark=None):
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
    if mark:                                              # a level to compare with: a dashed line and its name at the left
        my = y(mark[0])
        o.append(f'<line x1="0" y1="{my:.1f}" x2="{W - right:.1f}" y2="{my:.1f}" stroke="{theme["ink2"]}" stroke-width="1.5" stroke-dasharray="6 6"/>')
        o.append(f'<text x="0" y="{my - 10:.1f}" font-size="{fs}" fill="{theme["ink2"]}">{mark[1]} '
                 f'<tspan font-weight="600" fill="{theme["ink"]}">{fmt(mark[0], 0, lang)}</tspan></text>')
    k = dates.index(week_from)
    stroke = 'fill="none" stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round"'
    o.append(f'<path d="{path(pts[:k + 1])}" stroke="{theme["bar"]}" {stroke}/>')
    o.append(f'<path d="{path(pts[k:])}" stroke="{acc}" {stroke}/>')
    ih = closes.index(hi)                                 # the high: a dot and its name above it
    hx, hy = pts[ih]
    o.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="6.5" fill="{theme["ink"]}" stroke="#fff" stroke-width="3"/>')
    o.append(f'<text x="{hx:.1f}" y="{hy - 14:.1f}" text-anchor="middle" font-size="{fs}" fill="{theme["ink"]}">'
             f'{high_word} <tspan font-weight="600">{fmt(hi, 0, lang)}</tspan></text>')
    ex, ey = pts[-1]                                      # the last close: an orange dot and the level beside it
    o.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="6.5" fill="{acc}" stroke="#fff" stroke-width="3"/>')
    o.append(f'<text x="{ex + 13:.1f}" y="{ey + fs * .35:.1f}" font-size="{fs}" font-weight="600" fill="{theme["ink"]}">{fmt(closes[-1], 0, lang)}</text>')
    o.append("</svg>")
    return "\n".join(o)


def sentiment_svg(idx, t, lang, width_mm, theme):
    """The EconoBeats Sentiment Index (data/sentiment_index.json) as one reading: the score written as 33/100, its
    state, and a ruler of fifty marks running from fear to euphoria with the mark of today's reading tall and orange.
    Nothing about how it is made and no earlier value (R23). `t` holds the words: label, states."""
    W = 660
    mm = W / width_mm
    pt = lambda p: round(p * mm * 25.4 / 72, 1)
    fs, mid, big = pt(9.6), pt(12.6), pt(22.6)            # --sm, --md, --xl
    ink, ink2 = theme["ink"], theme["ink2"]
    zones = ["fear", "caution", "optimism", "euphoria"]
    score = idx["score"]
    num = fmt(score, 0, lang)
    o = []
    # the reading, written directly as 33/100, and the state as a tag (the shape of the platform's state tag)
    y0 = big * .76
    o.append(f'<text x="0" y="{y0:.1f}" font-size="{big}" fill="{ink}"><tspan font-weight="600">{num}</tspan>'
             f'<tspan font-weight="300" fill="{ink2}">/100</tspan></text>')
    tag = t["states"][idx["state"]]
    th = mid * 1.6
    tw = len(tag) * mid * .6 + th * .5 + 34
    ty = y0 - th + 4
    o.append(f'<path d="M{W - tw + th / 2:.1f},{ty:.1f} H{W - 8:.1f} a8,8 0 0 1 8,8 V{ty + th - 8:.1f} a8,8 0 0 1 -8,8 H{W - tw + th / 2:.1f} '
             f'L{W - tw:.1f},{ty + th / 2:.1f} z" fill="{ink}"/>')
    o.append(f'<text x="{W - (tw - th / 2) / 2:.1f}" y="{ty + th / 2 + mid * .35:.1f}" text-anchor="middle" font-size="{mid}" '
             f'font-weight="600" fill="#fff">{tag}</text>')
    # the ruler: fifty marks, black at fear, grey in the middle, blue at euphoria
    n, tall, low = 50, 78, 44
    pitch = W / n
    bw = 6.4
    base = y0 + 26 + tall
    mix = lambda a, b, k: "#" + "".join(f"{round(int(a[i:i + 2], 16) + (int(b[i:i + 2], 16) - int(a[i:i + 2], 16)) * k):02X}" for i in (1, 3, 5))
    def colour(v):
        return mix("#16181C", "#C3C8CF", v / 50) if v <= 50 else mix("#C3C8CF", theme["bar"], (v - 50) / 50)
    here = min(int(score / 100 * n), n - 1)
    for i in range(n):
        x0 = i * pitch + (pitch - bw) / 2
        if i == here:
            for grow, op in ((9, .10), (5, .16)):         # a soft glow, drawn as shapes so that it prints sharp
                o.append(f'<rect x="{x0 - grow:.1f}" y="{base - tall - grow:.1f}" width="{bw + 2 * grow:.1f}" height="{tall + 2 * grow:.1f}" '
                         f'rx="{bw / 2 + grow:.1f}" fill="{ACC}" opacity="{op}"/>')
            o.append(f'<rect x="{x0 - 1:.1f}" y="{base - tall:.1f}" width="{bw + 2:.1f}" height="{tall}" rx="{bw / 2 + 1:.1f}" fill="{ACC}"/>')
        else:
            o.append(f'<rect x="{x0:.1f}" y="{base - low:.1f}" width="{bw}" height="{low}" rx="{bw / 2}" fill="{colour((i + .5) * 100 / n)}"/>')
    for k, name in enumerate(zones):                      # the four states, named under their quarter of the ruler
        on = name == idx["state"]
        o.append(f'<text x="{(k + .5) * W / 4:.1f}" y="{base + fs * 1.25:.1f}" text-anchor="middle" font-size="{fs}" '
                 f'font-weight="{600 if on else 400}" fill="{ink if on else ink2}">{t["states"][name]}</text>')
    H = round(base + fs * 1.25 + 10)
    label = f'{t["label"]}: {num}/100, {tag}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{label}" '
            f'font-family="Geist, Arial, sans-serif">' + "\n".join(o) + "</svg>")


def index_series(edition_dir, numbers, months=6):
    """The S&P 500's daily closes over the last `months` months, up to the close the edition's prices run to."""
    end = dt.date.fromisoformat(numbers["week_end_close"])
    start = (end - dt.timedelta(days=round(30.5 * months))).isoformat()
    return [(r["date"], float(r["close"])) for r in csv.DictReader(open(os.path.join(edition_dir, "data", "daily.csv")))
            if r["symbol"] == "^GSPC" and start <= r["date"] <= end.isoformat()]


def index_chart(edition_dir, numbers, c, lang, acc=ACC, mark=None, orange_from=None):
    """Market Pulse, in every edition: the S&P 500's daily closes over the last months, with the last high and the
    last close named and the week the edition is about in orange."""
    ch = c["chart"]
    rows = index_series(edition_dir, numbers, ch.get("months", 6))
    return line_svg([d for d, _ in rows], [v for _, v in rows], orange_from or numbers["week_start_close"], lang, ch["caption"], COL_MM,
                    c.get("layout", {}).get("chart_height", 300), LIGHT, ch["high_word"], acc, mark)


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


CARD_MM = 50.88   # the first of the three columns of the update's black card: (192 − 2 × 5.2 padding − 2 × 6 gap) × .9 / 3 (edition.css)


def compare_svg(groups, lang, width_mm=CARD_MM):
    """Then and now, on the black card: for each measure a short title and two thin bars, the earlier day in grey and
    the day the update is about in orange, each named at the left and with its value at the end. Every measure has its
    own scale from zero. `groups` = [(title, [(name, value, text), (name, value, text)]), ...]."""
    W = 660
    fs = round(9.6 * W / (width_mm / 25.4 * 72), 1)
    pitch, x0 = fs * 1.3, fs * 3.6
    room = fs * (.62 * max(len(tx) for _, rows in groups for _, _, tx in rows) + .7)   # for the value after the longest bar
    o, yy = [], fs
    for title, rows in groups:
        o.append(f'<text x="0" y="{yy:.1f}" font-size="{fs}" fill="#B4B8BF">{title}</text>')
        top = max(v for _, v, _ in rows)
        for i, (name, v, txt) in enumerate(rows):
            yy += pitch
            w = v / top * (W - x0 - room)
            o.append(f'<text x="0" y="{yy:.1f}" font-size="{fs}" fill="#fff">{name}</text>')
            o.append(f'<rect x="{x0:.1f}" y="{yy - fs * .62:.1f}" width="{w:.1f}" height="{fs * .62:.1f}" rx="{fs * .31:.1f}" '
                     f'fill="{ACC if i == len(rows) - 1 else "#8A8F98"}"/>')
            o.append(f'<text x="{x0 + w + fs * .4:.1f}" y="{yy:.1f}" font-size="{fs}" font-weight="600" fill="#fff">{txt}</text>')
        yy += pitch * 1.2
    H = round(yy - pitch * 1.2 + fs * .35)
    label = "; ".join(f"{t}: " + ", ".join(f"{nm} {tx}" for nm, _, tx in rows) for t, rows in groups)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{label}" '
            f'font-family="Geist, Arial, sans-serif">' + "\n".join(o) + "</svg>")


# ---------- build ----------

UPDATE_WORDS = 480   # the mid-week update: about a fifth shorter than the Monday edition (WORKFLOW.md, step 10)


def build_update(edition_dir, lang):
    """A mid-week Market Update (a folder under updates/): its own template and figures, the same page checks."""
    date = os.path.basename(edition_dir)
    numbers = json.load(open(os.path.join(edition_dir, "data", "numbers.json")))
    raw = json.load(open(os.path.join(edition_dir, f"content.{lang}.json")))
    c = fill(raw, update_figures(numbers, lang))
    env = Environment(loader=FileSystemLoader(os.path.join(ROOT, "template")), autoescape=False,
                      trim_blocks=True, lstrip_blocks=True)
    u, pl = numbers["update"], numbers["update"].get("prior_six_month_low")
    # the earlier six-month low, when the content names it: a dashed line on the chart, and that day against this one
    mark = (pl["level"], c["chart"]["mark_label"]) if pl and c["chart"].get("mark_label") else None
    cmp_svg = ""
    if pl and c["answer"].get("compare"):
        # the day of that low against the day the update is about, on the measures the content lists:
        # day_fall (the day's loss), vix, below_record (distance under the record close), y10 (the 10-year yield)
        t, now = c["answer"]["compare"], u["now"]
        shape = {"day_fall": lambda d: (abs(d["day_pct"]), fmt(abs(d["day_pct"]), 1, lang) + "%"),
                 "vix": lambda d: (d["vix"], fmt(d["vix"], 1, lang)),
                 "below_record": lambda d: (d["below_record_pct"], fmt(d["below_record_pct"], 1, lang) + "%"),
                 "y10": lambda d: (d["y10"], fmt(d["y10"], 2, lang) + "%")}
        cmp_svg = compare_svg([(title, [(t["then"],) + shape[m](pl), (t["now"],) + shape[m](now)]) for title, m in t["rows"]], lang)
    out_dir = os.path.join(edition_dir, "build")
    os.makedirs(out_dir, exist_ok=True)
    rel = os.path.relpath(ROOT, out_dir)
    html = env.get_template("update.html.j2").render(
        lang=lang, c=c, chart_svg=index_chart(edition_dir, numbers, c, lang, mark=mark,
                              orange_from=pl["date"] if pl and c["chart"].get("orange_from_low") else None), cmp_svg=cmp_svg,
        css_href=f"{rel}/template/edition.css", logo_href=f"{rel}/brand/logo.png")
    name = f"market-update-{date}-{lang}"
    html_path = os.path.join(out_dir, name + ".html")
    open(html_path, "w", encoding="utf-8").write(html)
    pdf_path = os.path.join(edition_dir, name + ".pdf")
    subprocess.run(["node", os.path.join(ROOT, "scripts", "render.mjs"), html_path, pdf_path,
                    os.path.join(out_dir, name + ".png"), str(UPDATE_WORDS)], check=True)
    from pypdf import PdfReader
    pages = len(PdfReader(pdf_path).pages)
    if pages != 1:
        raise SystemExit(f"{pdf_path}: {pages} pages, the update must be exactly one A4 page")
    return pdf_path


def build(edition_dir, lang):
    edition_dir = os.path.abspath(edition_dir)
    if os.path.basename(os.path.dirname(edition_dir)) == "updates":
        return build_update(edition_dir, lang)
    date = os.path.basename(edition_dir)
    numbers = json.load(open(os.path.join(edition_dir, "data", "numbers.json")))
    sent_path = os.path.join(edition_dir, "data", "sentiment.json")
    numbers["sentiment"] = json.load(open(sent_path)) if os.path.exists(sent_path) else None
    si_path = os.path.join(edition_dir, "data", "sentiment_index.json")
    numbers["sentiment_index"] = json.load(open(si_path)) if os.path.exists(si_path) else None
    ss_path = os.path.join(edition_dir, "data", "santa_study.json")
    numbers["santa_study"] = json.load(open(ss_path)) if os.path.exists(ss_path) else None
    rs_path = os.path.join(edition_dir, "data", "rally_study.json")
    numbers["rally_study"] = json.load(open(rs_path)) if os.path.exists(rs_path) else None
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
