#!/usr/bin/env python3
"""Recompute every market figure an edition may quote, from the saved data files.

    python3 scripts/week_numbers.py editions/2026-12-14            # prints the table
    python3 scripts/week_numbers.py editions/2026-12-14 --write    # also writes data/numbers.json

The week is the last full Monday-Friday before the edition date. Changes compare the
last close of that week with the last close of the week before (WORKFLOW.md, step 3).
"""
import csv
import datetime as dt
import json
import os
import sys
from collections import defaultdict


def load_daily(edition_dir):
    series = defaultdict(dict)
    with open(os.path.join(edition_dir, "data", "daily.csv")) as f:
        for row in csv.DictReader(f):
            series[row["symbol"]][dt.date.fromisoformat(row["date"])] = float(row["close"])
    return series


def load_treasury(edition_dir):
    out = {}
    with open(os.path.join(edition_dir, "data", "treasury.csv")) as f:
        for row in csv.DictReader(f):
            d = dt.datetime.strptime(row["Date"], "%m/%d/%Y").date()
            out[d] = {k: float(v) for k, v in row.items() if k != "Date" and v not in ("", "N/A")}
    return out


def last_on_or_before(series, day):
    days = [d for d in series if d <= day]
    if not days:
        return None, None
    d = max(days)
    return d, series[d]


def week_bounds(edition_date):
    """Friday that closes the week under review, and the Friday before it."""
    end = edition_date - dt.timedelta(days=(edition_date.weekday() - 4) % 7 or 7)
    return end - dt.timedelta(days=7), end


def compute(edition_dir):
    edition_date = dt.date.fromisoformat(os.path.basename(os.path.normpath(edition_dir)))
    prev_fri, fri = week_bounds(edition_date)
    daily = load_daily(edition_dir)
    tsy = load_treasury(edition_dir)
    year_end = dt.date(fri.year - 1, 12, 31)
    out = {"edition": edition_date.isoformat(), "week_start_close": prev_fri.isoformat(),
           "week_end_close": fri.isoformat(), "assets": {}, "treasury": {}, "fed_funds": {}, "facts": {}}

    for sym, s in sorted(daily.items()):
        if sym.startswith("ZQ"):
            continue
        d1, c1 = last_on_or_before(s, fri)
        d0, c0 = last_on_or_before(s, prev_fri)
        dy, cy = last_on_or_before(s, year_end)
        if c1 is None or c0 is None:
            continue
        row = {"close": round(c1, 4), "close_date": d1.isoformat(), "prev_close": round(c0, 4),
               "prev_date": d0.isoformat(), "week_pct": round((c1 / c0 - 1) * 100, 2)}
        if cy:
            row["ytd_pct"] = round((c1 / cy - 1) * 100, 1)
        # day-by-day changes inside the week
        days = sorted(d for d in s if prev_fri < d <= fri)
        prev = c0
        row["days"] = {}
        for d in days:
            row["days"][d.isoformat()] = {"close": round(s[d], 4), "pct": round((s[d] / prev - 1) * 100, 2)}
            prev = s[d]
        out["assets"][sym] = row

    # Treasury par yields (primary source): level and change in basis points
    d1, y1 = last_on_or_before(tsy, fri)
    d0, y0 = last_on_or_before(tsy, prev_fri)
    for tenor in ("2 Yr", "10 Yr", "30 Yr"):
        out["treasury"][tenor] = {"level": y1[tenor], "date": d1.isoformat(), "prev": y0[tenor],
                                  "prev_date": d0.isoformat(), "change_bp": round((y1[tenor] - y0[tenor]) * 100)}
    out["treasury"]["daily_10y"] = {d.isoformat(): tsy[d]["10 Yr"] for d in sorted(tsy) if prev_fri <= d <= fri}
    out["treasury"]["daily_2y"] = {d.isoformat(): tsy[d]["2 Yr"] for d in sorted(tsy) if prev_fri <= d <= fri}

    # Fed funds futures: implied average rate per contract month = 100 - price
    for sym, s in sorted(daily.items()):
        if not sym.startswith("ZQ"):
            continue
        d1, c1 = last_on_or_before(s, fri)
        d0, c0 = last_on_or_before(s, prev_fri)
        if c1 is None:
            continue
        out["fed_funds"][sym] = {"implied": round(100 - c1, 3), "date": d1.isoformat(),
                                 "implied_prev": round(100 - c0, 3) if c0 else None}

    # S&P 500 context: record close, drawdown, rank of the week and of its worst day this year
    spx = daily["^GSPC"]
    hist = {d: c for d, c in spx.items() if d <= fri}
    ath_day = max(hist, key=hist.get)
    out["facts"]["spx_record_close"] = {"date": ath_day.isoformat(), "level": round(hist[ath_day], 2),
                                        "drawdown_pct": round((hist[fri] / hist[ath_day] - 1) * 100, 2)}
    days = sorted(hist)
    day_ret = sorted(((hist[b] / hist[a] - 1) * 100, b.isoformat()) for a, b in zip(days, days[1:]) if b.year == fri.year)
    out["facts"]["spx_worst_days_this_year"] = [(round(r, 2), d) for r, d in day_ret[:5]]
    fridays = {}
    for d in days:
        fridays[d.isocalendar()[:2]] = d  # last trading day of each ISO week
    wk = [fridays[k] for k in sorted(fridays)]
    wk_ret = sorted(((hist[b] / hist[a] - 1) * 100, b.isoformat()) for a, b in zip(wk, wk[1:]) if b.year == fri.year)
    out["facts"]["spx_worst_weeks_this_year"] = [(round(r, 2), d) for r, d in wk_ret[:5]]

    # Brent: last earlier close at or below the latest close
    brent = {d: c for d, c in daily["BZ=F"].items() if d <= fri}
    lower = [d for d in brent if d < fri and brent[d] <= brent[fri]]
    out["facts"]["brent_lowest_close_since"] = max(lower).isoformat() if lower else None
    dxy = {d: c for d, c in daily["DX-Y.NYB"].items() if fri - dt.timedelta(days=365) <= d <= fri}
    top = max(dxy, key=dxy.get)
    out["facts"]["dxy_12m_high_close"] = {"date": top.isoformat(), "level": round(dxy[top], 2)}
    return out


def main():
    edition_dir = sys.argv[1]
    n = compute(edition_dir)
    print("week: close %s -> close %s" % (n["week_start_close"], n["week_end_close"]))
    for sym, r in n["assets"].items():
        days = "  ".join("%s %+.2f%%" % (d[5:], v["pct"]) for d, v in r["days"].items())
        print("%-10s %12.4f  wk %+6.2f%%  ytd %7s  | %s" % (sym, r["close"], r["week_pct"],
              ("%+.1f%%" % r["ytd_pct"]) if "ytd_pct" in r else "n/a", days))
    for t, r in n["treasury"].items():
        print("UST", t, r)
    for sym, r in n["fed_funds"].items():
        print(sym, r)
    for k, v in n["facts"].items():
        print(k, v)
    if "--write" in sys.argv:
        path = os.path.join(edition_dir, "data", "numbers.json")
        json.dump(n, open(path, "w"), indent=1)
        print("wrote", path)


if __name__ == "__main__":
    main()
