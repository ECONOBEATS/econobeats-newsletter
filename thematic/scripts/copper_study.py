#!/usr/bin/env python3
"""The counts behind the copper edition, from the downloaded prices only (thematic/scripts/fetch.py).

    python3 thematic/scripts/copper_study.py thematic/editions/copper-2026-12

Writes <edition>/data/study.json:
  price     the London (LME) cash price by day: record, lowest since, last, change by year; by month (World Bank,
            with the month in progress taken from the daily price); the COMEX record close
  lme_stock copper in LME warehouses: now, at the end of last year, the year's high
  real      the yearly average in constant 2010 dollars (World Bank): the highest years
  stocks    how closely copper moved with the S&P 500: correlation of weekly changes, year by year, since 2001
  ratio     the price of copper divided by the price of aluminium, by month since 1960
  records   every time since 1960 that the monthly price set a record and then fell 15% or more: how deep the fall went,
            where the price stood 12 months after the month the fall passed 15%, how long the next record took
  miners    what the shares of copper miners did while the metal fell from its record
Definitions and limits are in the edition's sources.md.
"""
import csv
import datetime as dt
import json
import math
import os
import statistics as st
import sys
from collections import defaultdict

LB_PER_TONNE = 2204.62262
FALL = 0.15          # a fall from a record counts from 15% on the monthly average


def load(edition):
    daily, monthly, annual = defaultdict(list), defaultdict(list), defaultdict(dict)
    for r in csv.DictReader(open(os.path.join(edition, "data", "daily.csv"))):
        daily[r["symbol"]].append((dt.date.fromisoformat(r["date"]), float(r["close"])))
    for r in csv.DictReader(open(os.path.join(edition, "data", "worldbank_monthly.csv"))):
        monthly[r["series"]].append((r["period"], float(r["value"])))
    for r in csv.DictReader(open(os.path.join(edition, "data", "worldbank_annual.csv"))):
        annual[(r["series"], r["basis"])][int(r["period"])] = float(r["value"])
    lme = [(dt.date.fromisoformat(r["date"]), float(r["cash_usd_t"]), float(r["stock_t"]) if r["stock_t"] else None)
           for r in csv.DictReader(open(os.path.join(edition, "data", "lme_daily.csv"))) if r["cash_usd_t"]]
    return daily, monthly, annual, lme


def weekly_changes(series):
    last = {}
    for d, v in series:
        last[d.isocalendar()[:2]] = v                    # the last close of each ISO week
    keys = sorted(last)
    return {k: math.log(last[k] / last[p]) for p, k in zip(keys, keys[1:])}


def corr(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))


def at_or_before(series, day):
    return [p for p in series if p[0] <= day][-1]


def records(months, vals):
    """Each record month followed by a fall of FALL or more before the next record."""
    out, i, n = [], 0, len(vals)
    while i < n:
        if vals[i] >= max(vals[: i + 1]):
            j, trig = i + 1, None
            while j < n and vals[j] < vals[i]:
                if vals[j] <= vals[i] * (1 - FALL):
                    trig = j
                    break
                j += 1
            if trig is not None:
                k = trig
                while k < n and vals[k] < vals[i]:
                    k += 1                                # k: the month of the next record
                seg = vals[i:k]
                low = min(seg)
                out.append({
                    "record_month": months[i], "record": round(vals[i]), "passed_15_month": months[trig],
                    "low_month": months[i + seg.index(low)], "low_pct": round((low / vals[i] - 1) * 100, 1),
                    "after_12m_pct": round((vals[trig + 12] / vals[trig] - 1) * 100, 1) if trig + 12 < n else None,
                    "next_record_month": months[k] if k < n else None, "months_to_next_record": (k - i) if k < n else None,
                    "path": [round(v / vals[i] * 100, 1) for v in vals[i: min(i + 61, n)]],     # five years, record = 100
                })
                i = k
                continue
        i += 1
    return out


def main():
    edition = sys.argv[1]
    daily, monthly, annual, lme = load(edition)
    cu = monthly["Copper"]
    cash = [(d, v) for d, v, _ in lme]
    last_day = cash[-1][0]
    this_month = f"{last_day.year}M{last_day.month:02d}"
    month_to_date = None
    if cu[-1][0] < this_month:                           # the month in progress: the average of the daily LME cash price so far
        month_to_date = st.mean(v for d, v in cash if (d.year, d.month) == (last_day.year, last_day.month))
        cu = cu + [(this_month, month_to_date)]
    months, vals = [m for m, _ in cu], [v for _, v in cu]
    hg, spx = daily["HG=F"], daily["^GSPC"]
    out = {}

    # ---- price (London Metal Exchange, cash settlement, USD per tonne)
    year_avg = lambda y: st.mean(v for m, v in cu if m.startswith(str(y)))
    rec_i = vals.index(max(vals))
    peak = max(cash, key=lambda p: p[1])
    low = min((p for p in cash if p[0] > peak[0]), key=lambda p: p[1])
    end = lambda y: at_or_before(cash, dt.date(y, 12, 31))[1]
    day = lambda p: {"date": p[0].isoformat(), "usd_t": p[1]}
    stock = [(d, s_) for d, _, s_ in lme if s_ is not None]
    hg_peak = max(hg, key=lambda p: p[1])
    out["price"] = {
        "record": day(peak), "low_since": {**day(low), "pct_from_record": round((low[1] / peak[1] - 1) * 100, 1)},
        "last": {**day(cash[-1]), "pct_from_record": round((cash[-1][1] / peak[1] - 1) * 100, 1)},
        "end_2024": end(2024), "end_2025": end(2025),
        "pct_2025": round((end(2025) / end(2024) - 1) * 100, 1), "pct_2026": round((cash[-1][1] / end(2025) - 1) * 100, 1),
        "pct_since_end_2024": round((cash[-1][1] / end(2024) - 1) * 100, 1),
        "avg_2024": round(year_avg(2024)), "avg_2025": round(year_avg(2025)), "avg_2026": round(st.mean(v for d, v in cash if d.year == 2026)),
        "avg_2026_vs_2025_pct": round((st.mean(v for d, v in cash if d.year == 2026) / st.mean(v for d, v in cash if d.year == 2025) - 1) * 100, 1),
        "monthly_record": {"month": months[rec_i], "value": round(vals[rec_i])},
        "monthly_last": {"month": months[-1], "value": round(vals[-1]), "month_to_date": month_to_date is not None,
                         "pct_from_record": round((vals[-1] / vals[rec_i] - 1) * 100, 1)},
        "nov_2026_pct": round((at_or_before(cash, dt.date(2026, 11, 30))[1] / at_or_before(cash, dt.date(2026, 10, 31))[1] - 1) * 100, 1),
        "comex_record_close": {"date": hg_peak[0].isoformat(), "usd_lb": round(hg_peak[1], 4)},
        "comex_last_pct_from_record": round((hg[-1][1] / hg_peak[1] - 1) * 100, 1),
        "daily": [{"date": d.isoformat(), "v": v} for d, v in cash if d >= dt.date(2024, 1, 1)],
        "monthly": [{"month": m, "v": round(v)} for m, v in cu],
    }
    # month-end to month-end changes: how November 2026 compares with every month since the series starts
    month_end = {}
    for d, v in cash:
        month_end[(d.year, d.month)] = v
    mk = sorted(month_end)
    changes = [(k, (month_end[k] / month_end[q] - 1) * 100) for q, k in zip(mk, mk[1:])]
    nov = dict(changes)[(2026, 11)]
    worse = [k for k, c in changes if c <= nov and k < (2026, 11)][-1]
    out["price"]["nov_2026_largest_fall_since"] = f"{worse[0]}-{worse[1]:02d}"
    # the days around the report that the US tariff on refined copper was undecided (Reuters, 10 Sep 2026)
    a, b = at_or_before(cash, dt.date(2026, 9, 8)), at_or_before(cash, dt.date(2026, 9, 14))
    out["price"]["sep_8_to_14_pct"] = round((b[1] / a[1] - 1) * 100, 1)
    stock_peak = max((p for p in stock if p[0].year == last_day.year), key=lambda p: p[1])
    out["lme_stock"] = {"last": {"date": stock[-1][0].isoformat(), "t": stock[-1][1]}, "end_2025": at_or_before(stock, dt.date(2025, 12, 31))[1],
                        "times_end_2025": round(stock[-1][1] / at_or_before(stock, dt.date(2025, 12, 31))[1], 1),
                        "year_high": {"date": stock_peak[0].isoformat(), "t": stock_peak[1]}}

    # ---- constant dollars
    real, nominal = annual[("Copper", "real_2010")], annual[("Copper", "nominal")]
    top = sorted(real, key=lambda y: -real[y])[:5]
    out["real"] = {"first_year": min(real), "last_year": max(real), "top_years": [{"year": y, "real_2010_usd": round(real[y])} for y in top],
                   "series": [{"year": y, "real": round(real[y]), "nominal": round(nominal[y])} for y in sorted(real)]}

    # ---- copper and the stock market
    wc, ws = weekly_changes(hg), weekly_changes(spx)
    by_year = []
    for y in range(2001, hg[-1][0].year + 1):
        ks = [k for k in wc if k[0] == y and k in ws]
        if len(ks) >= 30:
            by_year.append({"year": y, "corr": round(corr([wc[k] for k in ks], [ws[k] for k in ks]), 2), "weeks": len(ks)})
    this = by_year[-1]
    before = [r for r in by_year[:-1]]
    out["stocks"] = {"by_year": by_year, "this_year": this, "rank_this_year": 1 + sum(r["corr"] > this["corr"] for r in before),
                     "years": len(by_year), "highest_before": max(before, key=lambda r: r["corr"]),
                     "mean_before": round(st.mean(r["corr"] for r in before), 2)}
    peak = hg_peak                                      # from here on: the COMEX close, the series that trades in the same hours as the shares
    base_day = at_or_before(hg, dt.date(2025, 12, 31))[0]
    idx = lambda s: [{"date": d.isoformat(), "v": round(v / at_or_before(s, base_day)[1] * 100, 2)} for d, v in s if d >= base_day]
    out["stocks"]["index_2026"] = {"copper": idx(hg), "spx": idx(spx), "base": base_day.isoformat()}

    # ---- copper against aluminium
    al = dict(monthly["Aluminum"])
    ratio = [(m, v / al[m]) for m, v in cu if m in al]
    rmax = max(ratio, key=lambda p: p[1])
    out["ratio"] = {"last": {"month": ratio[-1][0], "value": round(ratio[-1][1], 2)}, "record": {"month": rmax[0], "value": round(rmax[1], 2)},
                    "mean_since_1960": round(st.mean(v for _, v in ratio), 2),
                    "mean_2000_2019": round(st.mean(v for m, v in ratio if "2000" <= m[:4] <= "2019"), 2),
                    "months_above_4": sum(v >= 4 for _, v in ratio), "first_month_above_4": next(m for m, v in ratio if v >= 4),
                    "series": [{"month": m, "v": round(v, 3)} for m, v in ratio]}

    # ---- after a record and a fall of 15%
    eps = records(months, vals)
    done = [e for e in eps if e["months_to_next_record"] is not None]
    out["records"] = {"threshold_pct": FALL * 100, "episodes": eps, "n": len(done),
                      "higher_after_12m": sum(e["after_12m_pct"] > 0 for e in done), "lower_after_12m": sum(e["after_12m_pct"] <= 0 for e in done),
                      "median_months_to_next_record": st.median(e["months_to_next_record"] for e in done),
                      "fastest_months": min(e["months_to_next_record"] for e in done), "slowest_months": max(e["months_to_next_record"] for e in done),
                      "fell_more_than_half": sum(e["low_pct"] <= -50 for e in done),
                      "within_3_years": sum(e["months_to_next_record"] <= 36 for e in done)}
    cur = eps[-1] if eps and eps[-1]["months_to_next_record"] is None else None
    if cur:                                              # months from the current record month to the end of next year
        y, m = int(cur["record_month"][:4]), int(cur["record_month"][5:])
        horizon = (last_day.year + 1 - y) * 12 + (12 - m)
        out["records"].update(current=cur, horizon_months=horizon, within_horizon=sum(e["months_to_next_record"] <= horizon for e in done))

    # ---- miners while the metal fell
    since = {}
    for s in ("COPX", "FCX", "SCCO", "^GSPC", "SOXX", "GC=F", "DX-Y.NYB"):
        a = at_or_before(daily[s], peak[0])[1]
        since[s] = round((daily[s][-1][1] / a - 1) * 100, 1)
    wm = weekly_changes(daily["COPX"])
    ks = [k for k in wc if k in wm and k[0] >= 2011]
    beta = sum(wc[k] * wm[k] for k in ks) / sum(wc[k] ** 2 for k in ks)       # how much the fund moved for 1% in the metal, weekly, since 2011
    out["miners"] = {"since_copper_record_pct": since, "since_date": peak[0].isoformat(), "copper_since_record_pct": out["price"]["comex_last_pct_from_record"],
                     "copx_per_1pct_copper_weekly_since_2011": round(beta, 2)}

    json.dump(out, open(os.path.join(edition, "data", "study.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    p, r = out["price"], out["records"]
    print("price", {k: v for k, v in p.items() if k not in ("daily", "monthly")})
    print("lme stock", out["lme_stock"])
    print("real top", out["real"]["top_years"])
    print("stocks", this, "rank", out["stocks"]["rank_this_year"], "of", out["stocks"]["years"], "highest before", out["stocks"]["highest_before"], "mean before", out["stocks"]["mean_before"])
    print("ratio", {k: v for k, v in out["ratio"].items() if k != "series"})
    print("records", {k: v for k, v in r.items() if k != "episodes"})
    for e in r["episodes"]:
        print("  ", {k: v for k, v in e.items() if k != "path"})
    print("miners", out["miners"])


if __name__ == "__main__":
    main()
