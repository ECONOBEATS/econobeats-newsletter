#!/usr/bin/env python3
"""Download the market data an edition is built from and save it next to the edition.

    python3 scripts/fetch_data.py editions/2026-12-14

Writes into <edition>/data/:
    daily.csv      daily closes, one row per symbol and day (last 2 years)
    intraday.csv   30-minute bars for the chart symbols (last 10 sessions), UTC timestamps
    treasury.csv   US Treasury par yield curve for the year of the edition (primary source)
    effr.csv       effective federal funds rate, last 30 days (New York Fed, primary source)

Closes come from Yahoo Finance's chart API. Treasury and EFFR come from the official sites.
Everything quoted in an edition must be recomputed from these files (WORKFLOW.md, step 3 and 6).
"""
import csv
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request

DAILY = [
    # equities
    "^GSPC", "^IXIC", "^DJI", "^RUT", "^STOXX", "^GDAXI", "^FTSE", "^N225", "^VIX",
    # rates and FX
    "^TNX", "DX-Y.NYB", "EURUSD=X", "USDJPY=X", "EURRON=X",
    # commodities and crypto
    "BZ=F", "CL=F", "GC=F", "HG=F", "BTC-USD",
    # US sectors
    "XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB", "XLRE", "XLC", "SMH",
    # the S&P 500 with every stock at the same weight: how wide a move was
    "RSP",
    # single names that came up in the research
    "NVDA", "ORCL", "MU", "CAT", "VRT", "NBIS", "CRWV", "AVGO", "META",
]
INTRADAY = ["^GSPC", "^TNX", "BZ=F", "DX-Y.NYB", "^VIX"]
UA = {"User-Agent": "Mozilla/5.0"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=40).read()


def chart(symbol, rng, interval):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%s?range=%s&interval=%s" % (
        urllib.parse.quote(symbol), rng, interval)
    return json.loads(get(url))["chart"]["result"][0]


def fed_funds_contracts(edition_date):
    """Fed funds futures for the 14 months after the edition: ZQ + month code + year."""
    codes = "FGHJKMNQUVXZ"
    out = []
    y, m = edition_date.year, edition_date.month
    for _ in range(14):
        out.append("ZQ%s%02d.CBT" % (codes[m - 1], y % 100))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def main(edition_dir):
    edition_date = dt.date.fromisoformat(os.path.basename(os.path.normpath(edition_dir)))
    out = os.path.join(edition_dir, "data")
    os.makedirs(out, exist_ok=True)
    failed = []

    with open(os.path.join(out, "daily.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["symbol", "date", "close"])
        for sym in DAILY + fed_funds_contracts(edition_date):
            try:
                r = chart(sym, "2y", "1d")
                off = r["meta"].get("gmtoffset", 0)
                for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]):
                    if c is None:
                        continue
                    day = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date()
                    w.writerow([sym, day.isoformat(), "%.4f" % c])
            except Exception as e:  # a missing contract month must not stop the run
                failed.append((sym, str(e)))
            time.sleep(0.2)

    with open(os.path.join(out, "intraday.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["symbol", "bar_start_utc", "open", "high", "low", "close"])
        for sym in INTRADAY:
            try:
                r = chart(sym, "10d", "30m")
                q = r["indicators"]["quote"][0]
                for i, t in enumerate(r["timestamp"]):
                    if q["close"][i] is None:
                        continue
                    ts = dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
                    w.writerow([sym, ts] + ["%.4f" % q[k][i] for k in ("open", "high", "low", "close")])
            except Exception as e:
                failed.append((sym, str(e)))
            time.sleep(0.2)

    year = edition_date.year
    url = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
           "daily-treasury-rates.csv/%d/all?type=daily_treasury_yield_curve"
           "&field_tdr_date_value=%d&page&_format=csv" % (year, year))
    try:
        open(os.path.join(out, "treasury.csv"), "wb").write(get(url))
    except Exception as e:
        failed.append(("treasury", str(e)))

    try:
        rates = json.loads(get("https://markets.newyorkfed.org/api/rates/unsecured/effr/last/30.json"))["refRates"]
        with open(os.path.join(out, "effr.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["date", "effr", "target_from", "target_to"])
            for r in rates:
                w.writerow([r["effectiveDate"], r["percentRate"], r.get("targetRateFrom"), r.get("targetRateTo")])
    except Exception as e:
        failed.append(("effr", str(e)))

    print("saved to", out)
    for sym, err in failed:
        print("FAILED", sym, err)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
