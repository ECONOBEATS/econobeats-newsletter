#!/usr/bin/env python3
"""What followed the S&P 500's largest three-session rallies, and who led this week's rally.

    python3 scripts/rally_study.py editions/2026-12-21            # uses data/history/gspc.csv, downloads it if missing
    python3 scripts/rally_study.py editions/2026-12-21 --refresh  # downloads the history again

Reads   data/history/gspc.csv (daily closes of the S&P 500 since 1950, Yahoo Finance; shared by all editions),
        <edition>/data/numbers.json, <edition>/data/daily.csv
Writes  <edition>/data/rally_study.json

The study (used by the edition of 21 Dec 2026, theme "Was Tuesday the low?"):
  an episode   = the first session on which the close stood at least as far above the close three sessions earlier
                 as it did at the end of the edition's week; a new episode needs 21 sessions since the last one
  the low      = the lowest close of the ten sessions up to that day
  the low held = no close below it in the next 63 / 126 / 252 sessions
Nothing here is a forecast: it counts what happened. Never run it on a published edition's folder.
"""
import csv
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIST = os.path.join(ROOT, "data", "history", "gspc.csv")
SINCE = "1950-01-01"
GAP, LOOKBACK = 21, 10


def download():
    p1 = int(dt.datetime(1949, 12, 1, tzinfo=dt.timezone.utc).timestamp())
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=%d&period2=%d&interval=1d" % (
        urllib.parse.quote("^GSPC"), p1, int(time.time()))
    raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read()
    r = json.loads(raw)["chart"]["result"][0]
    off = r["meta"].get("gmtoffset", 0)
    os.makedirs(os.path.dirname(HIST), exist_ok=True)
    with open(HIST, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "close"])
        for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]):
            if c is not None:
                w.writerow([dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(), "%.4f" % c])


def study(dates, px, threshold):
    n = len(px)
    high, m = [], 0.0
    for p in px:
        m = max(m, p)
        high.append(m)
    episodes, last = [], -10 ** 9
    for i in range(3, n):
        gain = px[i] / px[i - 3] - 1
        if gain < threshold or i - last <= GAP:
            continue
        last = i
        lo_i = min(range(max(0, i - LOOKBACK), i + 1), key=lambda k: px[k])
        lo = px[lo_i]

        def held(h):
            seg = px[i + 1:i + 1 + h]
            if any(p < lo for p in seg):
                return False
            return True if len(seg) == h else None        # None: not enough time has passed to say

        def after(h):
            return round((px[i + h] / px[i] - 1) * 100, 2) if i + h < n else None

        episodes.append({
            "date": dates[i], "gain_3_sessions_pct": round(gain * 100, 2),
            "low_date": dates[lo_i], "low_below_high_pct": round((lo / high[lo_i] - 1) * 100, 2),
            "low_held_63": held(63), "low_held_126": held(126), "low_held_252": held(252),
            "after_63_pct": after(63), "after_126_pct": after(126)})
    return episodes


def main(edition_dir, refresh=False):
    if refresh or not os.path.exists(HIST):
        download()
    numbers = json.load(open(os.path.join(edition_dir, "data", "numbers.json")))
    end = numbers["week_end_close"]
    rows = [(r["date"], float(r["close"])) for r in csv.DictReader(open(HIST)) if SINCE <= r["date"] <= end]
    dates, px = [d for d, _ in rows], [p for _, p in rows]
    if dates[-1] != end:
        sys.exit("history ends %s, the edition's prices run to %s: run with --refresh" % (dates[-1], end))
    threshold = px[-1] / px[-4] - 1                       # this week's last three sessions
    ep = study(dates, px, threshold)
    now = ep[-1] if ep and ep[-1]["date"] > dates[-4] else None
    past = [e for e in ep if e is not now and e["low_held_63"] is not None]
    count = lambda rows_, key: sum(1 for e in rows_ if e[key])
    crisis = [e["date"] for e in past if "2008-09-01" <= e["date"] <= "2009-03-31"]
    out = {
        "history": {"source": "Yahoo Finance, ^GSPC daily closes", "from": dates[0], "to": dates[-1], "sessions": len(px)},
        "definition": {"gain_over_sessions": 3, "threshold_pct": round(threshold * 100, 2),
                       "sessions_between_episodes": GAP, "low_lookback_sessions": LOOKBACK},
        "this_week": now,
        "earlier_episodes": len(past),
        "after_a_fall_of_10pct_or_more": sum(1 for e in past if e["low_below_high_pct"] <= -10),
        "low_held_3_months": count(past, "low_held_63"),
        "low_held_6_months": count(past, "low_held_126"),
        "low_held_12_months": sum(1 for e in past if e["low_held_252"]),
        "higher_after_3_months": sum(1 for e in past if e["after_63_pct"] is not None and e["after_63_pct"] > 0),
        "higher_after_6_months": sum(1 for e in past if e["after_126_pct"] is not None and e["after_126_pct"] > 0),
        "fall_shallower_than_20pct": {
            "episodes": sum(1 for e in past if e["low_below_high_pct"] > -20),
            "low_held_3_months": sum(1 for e in past if e["low_below_high_pct"] > -20 and e["low_held_63"])},
        "crisis_2008_2009": {"episodes": len(crisis),
                             "low_broken": sum(1 for e in past if e["date"] in crisis and not e["low_held_63"])},
        "episodes": ep,
    }
    # who led the rally from the week's lowest close, and how each stands against the day of the S&P 500's record
    facts = numbers.get("facts", {})
    low_day = facts.get("spx_week_low", {}).get("date")
    rec_day = facts.get("spx_record_close", {}).get("date")
    daily = {}
    for r in csv.DictReader(open(os.path.join(edition_dir, "data", "daily.csv"))):
        daily.setdefault(r["symbol"], {})[r["date"]] = float(r["close"])
    lead = {}
    for sym in ("^GSPC", "RSP", "NVDA", "XLK", "SMH"):
        s = daily.get(sym, {})
        if end in s:
            lead[sym] = {
                "from_week_low_pct": round((s[end] / s[low_day] - 1) * 100, 2) if low_day in s else None,
                "since_spx_record_pct": round((s[end] / s[rec_day] - 1) * 100, 2) if rec_day in s else None}
    out["leaders"] = {"week_low_day": low_day, "spx_record_day": rec_day, "to": end, "assets": lead}
    path = os.path.join(edition_dir, "data", "rally_study.json")
    json.dump(out, open(path, "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "episodes"}, indent=1))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    main(os.path.normpath(args[0]), refresh="--refresh" in sys.argv)
