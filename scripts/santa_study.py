#!/usr/bin/env python3
"""The "Santa Claus rally" counted on the S&P 500 since 1950, and what followed the years in which it failed.

    python3 scripts/santa_study.py editions/2026-12-28            # uses data/history/gspc.csv, downloads it if missing
    python3 scripts/santa_study.py editions/2026-12-28 --refresh  # downloads the history again

Reads   data/history/gspc.csv (daily closes of the S&P 500 since 1950, Yahoo Finance; shared by all editions)
Writes  <edition>/data/santa_study.json

The study (used by the edition of 28 Dec 2026, theme "Does the Santa Claus rally say anything about next year?"):
  the window   = the last five sessions of December and the first two of January (Stock Trader's Almanac);
                 its return = the close of the seventh session against the close of the session before the first
  it failed    = that return is below zero
  what followed= the calendar year in which the window ends (last close of that year against the last close of the
                 year before), and the 63 sessions after the window's last session
  the baseline = every run of seven sessions since 1950, and every calendar year since 1951
The definitions were fixed before the results were looked at. Nothing here is a forecast: it counts what happened.
Never run it on a published edition's folder.
"""
import csv
import datetime as dt
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rally_study  # the download of the long history lives there

HIST = rally_study.HIST
FIRST_YEAR = 1950      # the first window: December 1950 into January 1951


def load():
    rows = list(csv.DictReader(open(HIST)))
    return [dt.date.fromisoformat(r["date"]) for r in rows], [float(r["close"]) for r in rows]


def pct(a, b):
    return round((a / b - 1) * 100, 2)


def study(dates, px):
    n = len(px)
    last_of_year = {}                                     # index of the last session of each calendar year
    first_of_year = {}
    for i, d in enumerate(dates):
        last_of_year[d.year] = i
        first_of_year.setdefault(d.year, i)
    windows = []
    for y in sorted(last_of_year):
        if y < FIRST_YEAR or y + 1 not in first_of_year:
            continue
        end_dec, start_jan = last_of_year[y], first_of_year[y + 1]
        if dates[end_dec].month != 12 or dates[end_dec].day < 28:
            continue                                      # the year is not over in the file: its window has not started
        first, base, last = end_dec - 4, end_dec - 5, start_jan + 1
        w = {"window": "%d/%02d" % (y, (y + 1) % 100), "first_session": dates[first].isoformat(), "base_close": round(px[base], 2),
             "sessions_known": min(7, n - first), "complete": last < n}
        if w["complete"]:
            w["last_session"] = dates[last].isoformat()
            w["return_pct"] = pct(px[last], px[base])
            w["first_session_pct"] = pct(px[first], px[base])
            if y + 1 in last_of_year and dates[last_of_year[y + 1]].month == 12 and dates[last_of_year[y + 1]].day >= 28:
                w["year_after_pct"] = pct(px[last_of_year[y + 1]], px[end_dec])       # the calendar year the window ends in
            if last + 63 < n:
                w["next_63_sessions_pct"] = pct(px[last + 63], px[last])
        else:
            w["so_far_pct"] = pct(px[n - 1], px[base])
            w["as_of"] = dates[n - 1].isoformat()
        windows.append(w)

    # the window that is open now: December is not over in the file, so the sessions still to come are counted
    # on the calendar (weekdays to 31 December; the exchange is open on all of them except Christmas Day)
    d, left = dates[-1], 0
    if d.month == 12:
        while d < dt.date(d.year, 12, 31):
            d += dt.timedelta(days=1)
            left += d.weekday() < 5 and d.day != 25
        if 0 < left < 5:
            first = n - (5 - left)
            windows.append({"window": "%d/%02d" % (d.year, (d.year + 1) % 100), "first_session": dates[first].isoformat(),
                            "base_date": dates[first - 1].isoformat(), "base_close": round(px[first - 1], 2), "complete": False,
                            "sessions_known": n - first, "so_far_pct": pct(px[-1], px[first - 1]), "as_of": dates[-1].isoformat(),
                            "year_so_far_pct": pct(px[-1], px[last_of_year[d.year - 1]])})
    done = [w for w in windows if w["complete"]]
    rets = [w["return_pct"] for w in done]
    failed = [w for w in done if w["return_pct"] < 0]
    worked = [w for w in done if w["return_pct"] >= 0]

    def after(group, key):
        vals = [w[key] for w in group if key in w]
        return {"cases": len(vals), "higher": sum(v > 0 for v in vals), "median_pct": round(statistics.median(vals), 1),
                "mean_pct": round(statistics.mean(vals), 1), "lower_by_10pct_or_more": sum(v <= -10 for v in vals)}

    i0 = next(i for i, d in enumerate(dates) if d.year >= FIRST_YEAR)
    any7 = [px[i] / px[i - 7] - 1 for i in range(i0 + 7, n)]
    years = [pct(px[last_of_year[y]], px[last_of_year[y - 1]]) for y in sorted(last_of_year)
             if y > FIRST_YEAR and y - 1 in last_of_year and dates[last_of_year[y]].month == 12 and dates[last_of_year[y]].day >= 28]
    streaks, run = [], 0                                  # the longest runs of failed windows
    for w in done:
        run = run + 1 if w["return_pct"] < 0 else 0
        streaks.append(run)
    first_up = [w for w in done if w["first_session_pct"] > 0]
    out = {
        "source": "S&P 500 daily closes, Yahoo Finance (^GSPC), %s to %s" % (dates[0].isoformat(), dates[-1].isoformat()),
        "definition": "last five sessions of December and first two of January; return from the close before the first of them",
        "windows_counted": len(done), "first_window": done[0]["window"], "last_window": done[-1]["window"],
        "ended_higher": len(worked), "ended_higher_pct": round(len(worked) / len(done) * 100),
        "ended_lower": len(failed), "mean_pct": round(statistics.mean(rets), 2), "median_pct": round(statistics.median(rets), 2),
        "any_7_sessions": {"runs": len(any7), "higher_pct": round(sum(r > 0 for r in any7) / len(any7) * 100),
                           "mean_pct": round(statistics.mean(any7) * 100, 2)},
        "longest_run_of_failures": max(streaks), "failures_in_a_row_now": streaks[-1],
        "last_10_windows": {"ended_higher": sum(w["return_pct"] >= 0 for w in done[-10:]),
                            "mean_pct": round(statistics.mean(w["return_pct"] for w in done[-10:]), 2)},
        "after_a_failed_window": {"year": after(failed, "year_after_pct"), "next_63_sessions": after(failed, "next_63_sessions_pct")},
        "after_a_window_that_rose": {"year": after(worked, "year_after_pct"), "next_63_sessions": after(worked, "next_63_sessions_pct")},
        "all_calendar_years": {"years": len(years), "higher": sum(v > 0 for v in years), "median_pct": round(statistics.median(years), 1)},
        "first_session_rose": {"windows": len(first_up), "ended_higher": sum(w["return_pct"] >= 0 for w in first_up)},
        "failed_windows": [{k: w.get(k) for k in ("window", "return_pct", "year_after_pct", "next_63_sessions_pct")} for w in failed],
        "current": next((w for w in windows if not w["complete"]), None),
        "windows": windows,
    }
    return out


def main():
    edition_dir = sys.argv[1]
    if "--refresh" in sys.argv or not os.path.exists(HIST):
        rally_study.download()
    dates, px = load()
    out = study(dates, px)
    path = os.path.join(edition_dir, "data", "santa_study.json")
    json.dump(out, open(path, "w"), indent=1)
    for k, v in out.items():
        if k not in ("windows",):
            print(k, json.dumps(v))
    print("wrote", path)


if __name__ == "__main__":
    main()
