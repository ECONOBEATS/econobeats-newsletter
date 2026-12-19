#!/usr/bin/env python3
"""EconoBeats Sentiment Index, version 2: one reading from 0 (fear) to 100 (euphoria).

    python3 scripts/sentiment_data.py                          # refresh data/sentiment/ first
    python3 scripts/sentiment_index.py editions/2026-12-14

Reads   data/sentiment/prices.csv, cftc.csv, aaii.csv   (scripts/sentiment_data.py; the AAII table is kept by hand)
Writes  <edition>/data/sentiment_index.json: the reading the edition prints, the three groups and nine measures
        behind it, the statistics the analysis quotes, and the daily history of the index.

Method. Nine measures in three groups; every measure is turned so that higher means more optimism.

    what investors do (prices)
        trend      S&P 500 against its own 125-day average
        breadth    share of the S&P 500 sector funds trading above their 50-day average
        haven      S&P 500 return over 20 days minus long US Treasuries (TLT)
        credit     high-yield bonds (HYG) return over 20 days minus 7-10 year US Treasuries (IEF)
    what they pay for protection (options)
        vix        VIX, the price of protection against falls                       (higher VIX = fear)
        term       VIX divided by the three-month VIX3M                             (above 1 = panic now)
        skew       Cboe SKEW, the price of protection against a large fall          (higher SKEW = fear)
    what they hold and say (positions and surveys)
        positions  asset managers' net long position in E-mini S&P 500 futures, as a share of open interest
                   (CFTC, as of Tuesday, published Friday afternoon before the close: used from that Friday)
        survey     AAII survey, bullish minus bearish (week to Wednesday, published Thursday: used from Thursday)

Each measure is compared with its own last five years (1,260 trading days, at least three years to start): its score
is the share of those days on which it stood lower, 0 to 100, ties counted as half. A group's score is the average
of its measures; the index is the average of the three groups, so prices, options and words weigh the same. Nothing is
fitted to returns, and a day's reading uses only what was published by that day.

States: below 25 fear, 25 to 50 caution, 50 to 75 optimism, 75 and above euphoria.

What the history says (computed below and saved under "analysis", so that the edition quotes it, not memory):
the index does not tell where the S&P 500 goes next - returns after low and high readings are much alike - but it
does tell how rough the road is: the lower the reading, the more volatile the following month.
The index describes positioning; it is not a forecast and not a signal to buy or sell.
"""
import csv
import datetime as dt
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "sentiment")
SECTORS = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB", "XLRE", "XLC"]
GROUPS = {
    "prices": ["trend", "breadth", "haven", "credit"],
    "options": ["vix", "term", "skew"],
    "words": ["positions", "survey"],
}
MIN_IN_GROUP = {"prices": 3, "options": 2, "words": 1}    # measures a group needs before it counts (early years)
WINDOW, MIN_WINDOW = 1260, 756
STATES = [(25, "fear"), (50, "caution"), (75, "optimism"), (101, "euphoria")]
VERSION = 2


def state(x):
    return next(name for limit, name in STATES if x < limit)


def load_prices(upto):
    px = {}
    for r in csv.DictReader(open(os.path.join(DATA, "prices.csv"))):
        if r["date"] <= upto:
            px.setdefault(r["symbol"], {})[r["date"]] = float(r["close"])
    days = sorted(d for d in px["^GSPC"] if d in px["^VIX"])
    out = {}
    for sym, series in px.items():                        # carried forward over a missing day, empty before the start
        a, last = np.full(len(days), np.nan), np.nan
        for i, d in enumerate(days):
            last = series.get(d, last)
            a[i] = last
        out[sym] = a
    return days, out


def weekly(days, path, date_col, value, lag_days):
    """A weekly series as a daily one: each value counts from the day it was public."""
    events = sorted(((dt.date.fromisoformat(r[date_col]) + dt.timedelta(days=lag_days)).isoformat(), value(r))
                    for r in csv.DictReader(open(path)))
    a, last, j = np.full(len(days), np.nan), np.nan, 0
    for i, d in enumerate(days):
        while j < len(events) and events[j][0] <= d:
            last = events[j][1]
            j += 1
        a[i] = last
    return a


def moving_average(a, k):
    out = np.full(len(a), np.nan)
    for i in range(k - 1, len(a)):
        w = a[i - k + 1:i + 1]
        if not np.isnan(w).any():
            out[i] = w.mean()
    return out


def change(a, k=20):
    out = np.full(len(a), np.nan)
    out[k:] = a[k:] / a[:-k] - 1
    return out


def measures(days, px):
    spx = px["^GSPC"]
    above, count = np.zeros(len(days)), np.zeros(len(days))
    for s in SECTORS:
        avg = moving_average(px[s], 50)
        ok = ~np.isnan(avg)
        above[ok] += px[s][ok] > avg[ok]
        count[ok] += 1
    return {
        "trend": spx / moving_average(spx, 125) - 1,
        "breadth": np.where(count >= 9, above / np.maximum(count, 1), np.nan),
        "haven": change(spx) - change(px["TLT"]),
        "credit": change(px["HYG"]) - change(px["IEF"]),
        "vix": -px["^VIX"],
        "term": -(px["^VIX"] / px["^VIX3M"]),
        "skew": -px["^SKEW"],
        "positions": weekly(days, os.path.join(DATA, "cftc.csv"), "report_date",
                            lambda r: (int(r["asset_mgr_long"]) - int(r["asset_mgr_short"])) / int(r["open_interest"]), 3),
        "survey": weekly(days, os.path.join(DATA, "aaii.csv"), "reported",
                         lambda r: float(r["bullish"]) - float(r["bearish"]), 0),
    }


def score(a):
    """Where each day's value stands in its own previous five years: 0 = lowest, 100 = highest."""
    out = np.full(len(a), np.nan)
    for i in range(len(a)):
        if np.isnan(a[i]):
            continue
        h = a[max(0, i - WINDOW):i]
        h = h[~np.isnan(h)]
        if len(h) >= MIN_WINDOW:
            out[i] = 100 * ((h < a[i]).sum() + .5 * (h == a[i]).sum()) / len(h)
    return out


def group_mean(scores, names, least):
    x = np.array([scores[k] for k in names])
    n = (~np.isnan(x)).sum(0)
    with np.errstate(invalid="ignore"):
        s = np.nansum(x, 0) / np.maximum(n, 1)
    return np.where(n >= least, s, np.nan)


def episodes(cond, apart=63):
    """First day of each stretch in which `cond` holds, stretches at least `apart` trading days apart."""
    out, last = [], -10 ** 9
    for i in np.flatnonzero(cond):
        if i - last >= apart:
            out.append(int(i))
        last = i
    return out


def analysis(days, spx, idx, groups):
    """The statistics an edition may quote about today's reading. All of it looks backwards."""
    n, ok = len(days), ~np.isnan(idx)
    now = idx[-1]
    fwd = {}
    for k in (21, 63, 126, 252):
        f = np.full(n, np.nan)
        f[:-k] = spx[k:] / spx[:-k] - 1
        fwd[k] = f
    r = np.diff(np.log(spx), prepend=np.nan)
    vol = np.full(n, np.nan)                               # volatility of the following 21 trading days, annualised
    for i in range(n - 21):
        vol[i] = r[i + 1:i + 22].std() * np.sqrt(252)

    def after(mask):
        row = {"days": int(mask.sum()), "share_of_days_pct": round(100 * mask.sum() / ok.sum(), 1)}
        for k in (21, 63, 126, 252):
            f = fwd[k][mask]
            f = f[~np.isnan(f)]
            row["after_%dd" % k] = {"median_pct": round(100 * float(np.median(f)), 1), "higher_pct": round(100 * float((f > 0).mean()))} if len(f) else None
        v = vol[mask]
        row["next_month_volatility_pct"] = round(100 * float(np.nanmedian(v)), 1)
        return row

    zones = {name: after(ok & (idx >= lo) & (idx < hi)) for (lo, hi), name in zip([(0, 25), (25, 50), (50, 75), (75, 101)], [s for _, s in STATES])}
    rank = lambda a: np.argsort(np.argsort(a))
    both = ok & ~np.isnan(vol)
    both_r = ok & ~np.isnan(fwd[63])
    gap = groups["words"] - groups["prices"]
    gok = ok & ~np.isnan(gap)
    wide = episodes(gok & (gap >= 50))
    ep = []
    for i in wide:
        ep.append({"date": days[i], "index": round(float(idx[i]), 1), "gap": round(float(gap[i]), 1),
                   "spx_after_63d_pct": None if np.isnan(fwd[63][i]) else round(100 * float(fwd[63][i]), 1),
                   "gap_after_21d": None if i + 21 >= n else round(float(gap[i + 21]), 1),
                   "prices_change_21d": None if i + 21 >= n else round(float(groups["prices"][i + 21] - groups["prices"][i]), 1),
                   "words_change_21d": None if i + 21 >= n else round(float(groups["words"][i + 21] - groups["words"][i]), 1)})
    done = [e for e in ep if e["gap_after_21d"] is not None]
    known = [e for e in ep if e["spx_after_63d_pct"] is not None]
    # protection cheap again while prices are still weak: options at least 20 points above prices, prices under 30
    ogap = groups["options"] - groups["prices"]
    ook = ok & ~np.isnan(ogap)
    oep = [i for i in episodes(ook & (ogap >= 20) & (groups["prices"] < 30)) if i + 21 < n]
    onar = [i for i in oep if ogap[i + 21] < ogap[i]]
    d5, r5 = idx[5::5] - idx[:-5:5], spx[5::5] / spx[:-5:5] - 1
    m5 = ~np.isnan(d5)
    return {
        "history_from": days[int(np.argmax(ok))],
        "days_in_history": int(ok.sum()),
        "share_of_days_at_or_below_now_pct": round(100 * float((idx[ok] <= now).mean()), 1),
        "after_each_state": zones,
        "all_days": after(ok),
        "rank_correlation_with_next_month_volatility": round(float(np.corrcoef(rank(idx[both]), rank(vol[both]))[0, 1]), 2),
        "rank_correlation_with_return_after_63d": round(float(np.corrcoef(rank(idx[both_r]), rank(fwd[63][both_r]))[0, 1]), 2),
        "weekly_change_vs_spx_week_r2": round(float(np.corrcoef(d5[m5], r5[m5])[0, 1] ** 2), 2),
        "words_minus_prices": {
            "now": round(float(gap[-1]), 1),
            "share_of_days_this_wide_pct": round(100 * float((gap[gok] >= gap[-1]).mean()), 1),
            "episodes_of_50_or_more": ep,
            "episodes_with_21d_known": len(done),
            "gap_narrower_after_21d": sum(e["gap_after_21d"] < e["gap"] for e in done),
            "closed_mostly_by_prices_rising": sum(e["prices_change_21d"] > -e["words_change_21d"] for e in done),
            "median_gap_after_21d": round(float(np.median([e["gap_after_21d"] for e in done])), 1),
            "episodes_with_63d_known": len(known),
            "spx_higher_after_63d": sum(e["spx_after_63d_pct"] > 0 for e in known),
        },
        "options_minus_prices": {
            "now": round(float(ogap[-1]), 1),
            "prices_group_now": round(float(groups["prices"][-1]), 1),
            "rule": "options - prices >= 20 and prices < 30; first day of each stretch, stretches 63 trading days apart",
            "share_of_days_under_rule_pct": round(100 * float((ook & (ogap >= 20) & (groups["prices"] < 30)).sum() / ook.sum()), 1),
            "episode_dates": [days[i] for i in oep],
            "episodes_with_21d_known": len(oep),
            "gap_narrower_after_21d": len(onar),
            "closed_mostly_by_prices_rising": int(sum((groups["prices"][i + 21] - groups["prices"][i]) > -(groups["options"][i + 21] - groups["options"][i]) for i in onar)),
            "spx_higher_after_21d": int(sum(fwd[21][i] > 0 for i in oep)),
        },
    }


def main(edition_dir):
    upto = json.load(open(os.path.join(edition_dir, "data", "numbers.json")))["week_end_close"]
    days, px = load_prices(upto)
    raw = measures(days, px)
    scores = {k: score(v) for k, v in raw.items()}
    groups = {g: group_mean(scores, names, MIN_IN_GROUP[g]) for g, names in GROUPS.items()}
    stack = np.array(list(groups.values()))
    idx = np.where(np.isnan(stack).any(0), np.nan, stack.mean(0))
    r1 = lambda x: round(float(x), 1)
    # the report each weekly measure used on the last day: the latest one public by then (same lags as in weekly())
    used = lambda path, col, lag: [r for r in csv.DictReader(open(os.path.join(DATA, path)))
                                   if (dt.date.fromisoformat(r[col]) + dt.timedelta(days=lag)).isoformat() <= days[-1]][-1]
    cftc, aaii = used("cftc.csv", "report_date", 3), used("aaii.csv", "reported", 0)
    out = {
        "indicator": "EconoBeats Sentiment Index",
        "version": VERSION,
        "as_of": days[-1],
        "score": r1(idx[-1]),
        "state": state(idx[-1]),
        "groups": {g: r1(v[-1]) for g, v in groups.items()},
        "measures": {k: r1(v[-1]) for k, v in scores.items()},
        "inputs": {
            "spx_vs_125d_avg_pct": round(float(raw["trend"][-1]) * 100, 2),
            "sector_funds_above_50d_avg_share": round(float(raw["breadth"][-1]), 2),
            "spx_minus_tlt_20d_pp": round(float(raw["haven"][-1]) * 100, 2),
            "hyg_minus_ief_20d_pp": round(float(raw["credit"][-1]) * 100, 2),
            "vix": float(px["^VIX"][-1]),
            "vix_over_vix3m": round(float(px["^VIX"][-1] / px["^VIX3M"][-1]), 3),
            "skew": float(px["^SKEW"][-1]),
            "asset_managers_net_long_share_of_open_interest": round(float(raw["positions"][-1]), 3),
            "cftc_report_date": cftc["report_date"],
            "aaii_bull_minus_bear_pp": round(float(raw["survey"][-1]), 1),
            "aaii_reported": aaii["reported"],
        },
        "week_ago": {"date": days[-6], "score": r1(idx[-6]), "state": state(idx[-6])},
        "window_days": WINDOW,
        "states": {"fear": "< 25", "caution": "25-50", "optimism": "50-75", "euphoria": ">= 75"},
        "analysis": analysis(days, px["^GSPC"], idx, groups),
        "history": [{"date": d, "score": r1(v)} for d, v in zip(days, idx) if not np.isnan(v)],
    }
    json.dump(out, open(os.path.join(edition_dir, "data", "sentiment_index.json"), "w"), indent=1)
    show = {k: v for k, v in out.items() if k != "history"}
    show["analysis"] = {k: v for k, v in out["analysis"].items() if k not in ("words_minus_prices", "after_each_state")}
    show["words_minus_prices"] = {k: v for k, v in out["analysis"]["words_minus_prices"].items() if k != "episodes_of_50_or_more"}
    print(json.dumps(show, indent=1))
    return out


if __name__ == "__main__":
    main(sys.argv[1])
