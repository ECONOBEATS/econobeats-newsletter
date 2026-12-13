#!/usr/bin/env python3
"""Download the long histories the EconoBeats Sentiment Index is computed from.

    python3 scripts/sentiment_data.py

Writes into data/sentiment/ (shared by all editions, refreshed before each one):
    prices.csv   daily closes since 2002: S&P 500, VIX, VIX3M, SKEW (index levels) and TLT, IEF, HYG and the
                 S&P 500 sector funds (adjusted closes). Source: Yahoo Finance chart API.
    cftc.csv     weekly positions in E-mini S&P 500 futures by trader group, since 2006.
                 Source: CFTC, Traders in Financial Futures, futures only (primary source).

Surveys are not downloaded here: the AAII survey refuses automated requests, so its weekly table is kept by hand in
data/sentiment/aaii.csv (date, bullish, neutral, bearish) when a history is available.
"""
import csv
import datetime as dt
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "sentiment")
UA = {"User-Agent": "Mozilla/5.0"}
START = "2002-07-01"
INDEXES = ["^GSPC", "^VIX", "^VIX3M", "^SKEW"]
FUNDS = ["TLT", "IEF", "HYG", "XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB", "XLRE", "XLC"]
CFTC_CODE = "13874A"                                      # E-mini S&P 500, Chicago Mercantile Exchange


def get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def prices():
    p1 = int(dt.datetime.fromisoformat(START).replace(tzinfo=dt.timezone.utc).timestamp())
    with open(os.path.join(OUT, "prices.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["symbol", "date", "close"])
        for sym in INDEXES + FUNDS:
            url = "https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=%d&period2=%d&interval=1d" % (
                urllib.parse.quote(sym), p1, int(time.time()))
            r = json.loads(get(url))["chart"]["result"][0]
            off = r["meta"].get("gmtoffset", 0)
            ind = r["indicators"]
            closes = ind["quote"][0]["close"] if sym.startswith("^") else ind["adjclose"][0]["adjclose"]
            n = 0
            for t, c in zip(r["timestamp"], closes):
                if c is not None:
                    w.writerow([sym, dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(), "%.4f" % c])
                    n += 1
            print(sym, n)
            time.sleep(0.2)


def cftc():
    files = ["fin_fut_txt_2006_2016.zip"] + ["fut_fin_txt_%d.zip" % y for y in range(2017, dt.date.today().year + 1)]
    rows = {}
    for name in files:
        z = zipfile.ZipFile(io.BytesIO(get("https://www.cftc.gov/files/dea/history/" + name)))
        for member in z.namelist():
            for r in csv.DictReader(io.TextIOWrapper(z.open(member), "latin-1")):
                if r["CFTC_Contract_Market_Code"].strip() != CFTC_CODE:
                    continue
                g = lambda k: int(float(r[k].strip()))
                day = r["Report_Date_as_YYYY-MM-DD"].strip().split(" ")[0]
                if "/" in day:                            # the 2006-2016 archive writes 1/10/2012
                    m, d, y = day.split("/")
                    day = "%s-%02d-%02d" % (y, int(m), int(d))
                rows[day] = [
                    g("Open_Interest_All"), g("Asset_Mgr_Positions_Long_All"), g("Asset_Mgr_Positions_Short_All"),
                    g("Lev_Money_Positions_Long_All"), g("Lev_Money_Positions_Short_All")]
        time.sleep(0.2)
    with open(os.path.join(OUT, "cftc.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["report_date", "open_interest", "asset_mgr_long", "asset_mgr_short", "lev_money_long", "lev_money_short"])
        for d in sorted(rows):
            w.writerow([d] + rows[d])
    print("cftc", len(rows), min(rows), max(rows))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--cftc-only" not in sys.argv:
        prices()
    cftc()
