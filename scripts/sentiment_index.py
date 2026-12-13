#!/usr/bin/env python3
"""EconoBeats Sentiment Index: what investors do with their money, on one scale from 0 (fear) to 100 (euphoria).

    python3 scripts/sentiment_index.py editions/2026-12-14            # download five years and compute
    python3 scripts/sentiment_index.py editions/2026-12-14 --offline  # recompute from the saved file

Writes into <edition>/data/:
    sentiment_long.csv    daily closes of the inputs, five years (adjusted closes for the funds)
    sentiment_index.json  the reading the edition prints: score, state, the five measures, a week and a month ago,
                          the low of the last six months, and the daily history of the score

Method (version 1, WORKFLOW.md step 3). Five measures of behaviour, none of them a survey:

    trend       S&P 500 against its own 125-day average                       higher = more optimism
    protection  VIX, the price of protection against falls                    lower  = more optimism
    breadth     how many of the 11 S&P 500 sectors trade above their
                50-day average                                                higher = more optimism
    haven       S&P 500 return over 20 days minus long US Treasuries (TLT)    higher = more optimism
    credit      high-yield bonds (HYG) return over 20 days minus
                7-10 year US Treasuries (IEF)                                 higher = more optimism

Each measure is compared with its own last three years (756 trading days): its score is the share of those days
on which it stood lower (for the VIX: higher), from 0 to 100, ties counted as half. The index is the plain average
of the five scores. Nothing is fitted or weighted, and a day's reading uses only data up to that day.

States: below 25 fear, 25 to 50 caution, 50 to 75 optimism, 75 and above euphoria.

The index describes positioning; it is not a forecast and not a signal to buy or sell.
"""
import csv
import datetime as dt
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_data import chart  # noqa: E402

SECTORS = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB", "XLRE", "XLC"]
SYMBOLS = ["^GSPC", "^VIX", "TLT", "HYG", "IEF"] + SECTORS
WINDOW = 756                      # three years of trading days: what "its own history" means
MEASURES = ["trend", "protection", "breadth", "haven", "credit"]
STATES = [(25, "fear"), (50, "caution"), (75, "optimism"), (101, "euphoria")]
VERSION = 1


def download(path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["symbol", "date", "close"])
        for sym in SYMBOLS:
            r = chart(sym, "5y", "1d")
            off = r["meta"].get("gmtoffset", 0)
            ind = r["indicators"]
            closes = ind["quote"][0]["close"] if sym.startswith("^") else ind["adjclose"][0]["adjclose"]
            for t, c in zip(r["timestamp"], closes):
                if c is not None:
                    day = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date()
                    w.writerow([sym, day.isoformat(), "%.4f" % c])
            time.sleep(0.2)


def load(path, upto):
    series = {}
    for r in csv.DictReader(open(path)):
        if r["date"] <= upto:
            series.setdefault(r["symbol"], {})[r["date"]] = float(r["close"])
    days = sorted(set.intersection(*(set(series[s]) for s in SYMBOLS)))   # days every input traded
    return days, {s: [series[s][d] for d in days] for s in SYMBOLS}


def mean(xs):
    return sum(xs) / len(xs)


def raw_measures(px):
    """The five measures for every day they can be computed, as {name: [value or None]}."""
    n = len(px["^GSPC"])
    spx, vix = px["^GSPC"], px["^VIX"]
    ret = lambda s, i, k=20: s[i] / s[i - k] - 1
    out = {m: [None] * n for m in MEASURES}
    for i in range(n):
        if i >= 124:
            out["trend"][i] = spx[i] / mean(spx[i - 124:i + 1]) - 1
        out["protection"][i] = -vix[i]
        if i >= 49:
            out["breadth"][i] = sum(px[s][i] > mean(px[s][i - 49:i + 1]) for s in SECTORS)
        if i >= 20:
            out["haven"][i] = ret(spx, i) - ret(px["TLT"], i)
            out["credit"][i] = ret(px["HYG"], i) - ret(px["IEF"], i)
    return out


def score(values, i):
    """Where today's value stands in its own last three years: 0 = lowest, 100 = highest."""
    hist = [v for v in values[i - WINDOW:i] if v is not None]
    if values[i] is None or len(hist) < WINDOW - 130:
        return None
    below = sum(v < values[i] for v in hist)
    ties = sum(v == values[i] for v in hist)
    return 100 * (below + ties / 2) / len(hist)


def state(x):
    return next(name for limit, name in STATES if x < limit)


def main(edition_dir, offline=False):
    data = os.path.join(edition_dir, "data")
    long_path = os.path.join(data, "sentiment_long.csv")
    if not offline:
        download(long_path)
    upto = json.load(open(os.path.join(data, "numbers.json")))["week_end_close"]
    days, px = load(long_path, upto)
    raw = raw_measures(px)

    hist = []
    for i in range(WINDOW, len(days)):
        parts = {m: score(raw[m], i) for m in MEASURES}
        if None in parts.values():
            continue
        hist.append({"date": days[i], "score": mean(list(parts.values())), **parts})

    last = hist[-1]
    back = lambda k: hist[-1 - k]
    six_months = [h for h in hist if h["date"] >= (dt.date.fromisoformat(last["date"]) - dt.timedelta(days=183)).isoformat()]
    low = min(six_months, key=lambda h: h["score"])
    high = max(six_months, key=lambda h: h["score"])
    i = len(days) - 1
    out = {
        "indicator": "EconoBeats Sentiment Index",
        "version": VERSION,
        "as_of": last["date"],
        "score": round(last["score"], 1),
        "state": state(last["score"]),
        "measures": {m: round(last[m], 1) for m in MEASURES},
        "inputs": {
            "spx_vs_125d_avg_pct": round(raw["trend"][i] * 100, 2),
            "vix": px["^VIX"][i],
            "sectors_above_50d_avg": raw["breadth"][i],
            "spx_minus_tlt_20d_pp": round(raw["haven"][i] * 100, 2),
            "hyg_minus_ief_20d_pp": round(raw["credit"][i] * 100, 2),
        },
        "week_ago": {"date": back(5)["date"], "score": round(back(5)["score"], 1), "state": state(back(5)["score"])},
        "month_ago": {"date": back(21)["date"], "score": round(back(21)["score"], 1), "state": state(back(21)["score"])},
        "low_6m": {"date": low["date"], "score": round(low["score"], 1)},
        "high_6m": {"date": high["date"], "score": round(high["score"], 1)},
        "window_days": WINDOW,
        "states": {"fear": "< 25", "caution": "25-50", "optimism": "50-75", "euphoria": ">= 75"},
        "history": [{"date": h["date"], "score": round(h["score"], 1)} for h in hist],
    }
    json.dump(out, open(os.path.join(data, "sentiment_index.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "history"}, indent=1))
    return out


if __name__ == "__main__":
    main(sys.argv[1], offline="--offline" in sys.argv)
