#!/usr/bin/env python3
"""Download the price data of a thematic edition, as listed in <edition>/edition.json.

    python3 thematic/scripts/fetch.py thematic/editions/copper-2026-12

Writes  <edition>/data/daily.csv            daily closes of the Yahoo Finance symbols (date, symbol, close)
        <edition>/data/lme_daily.csv        London Metal Exchange: cash settlement, three-month price, stock, by day since 2008
                                            (the public table of Westmetall, a metals trader; "lme_daily" in edition.json)
        <edition>/data/worldbank_monthly.csv  World Bank "Pink Sheet" monthly prices, nominal USD (month, series, value)
        <edition>/data/worldbank_annual.csv   the same series by year, nominal and in constant 2010 USD
        <edition>/data/source/…              the files downloaded, as they came
        <edition>/data/fetched.json          what was read, from where, when, and the last date of each series
Downloaded files are read as data only (python3 -I when run by hand on a file that came from outside).
"""
import csv
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request

import html
import re

import openpyxl

UA = {"User-Agent": "Mozilla/5.0"}


def get(url, timeout=90):
    for attempt in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
        except Exception:                                       # Yahoo answers 429 now and then: wait and ask again
            if attempt == 4:
                raise
            time.sleep(6 * (attempt + 1))


def yahoo(symbol, start="1999-12-31"):
    p1 = int(dt.datetime.fromisoformat(start).replace(tzinfo=dt.timezone.utc).timestamp())
    p2 = int(dt.datetime.now(dt.timezone.utc).timestamp()) + 86400
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}?period1={p1}&period2={p2}&interval=1d"
    r = json.loads(get(url))["chart"]["result"][0]
    closes = r["indicators"]["quote"][0]["close"]
    return [(dt.datetime.fromtimestamp(t, dt.timezone.utc).date().isoformat(), round(c, 6)) for t, c in zip(r["timestamp"], closes) if c is not None]


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def westmetall(field, first_year, last_year):
    """Daily LME cash settlement, three-month price and stock, one request per year."""
    out = {}
    for year in range(first_year, last_year + 1):
        page = get(f"https://www.westmetall.com/en/markdaten.php?action=table&field={field}&year={year}").decode("utf-8", "replace")
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, flags=re.S):
            c = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.S)]
            m = re.match(r"(\d{1,2})\. (\w+) (\d{4})$", c[0]) if len(c) == 4 else None
            if not m or m.group(2) not in MONTHS:
                continue
            num = lambda t: float(t.replace(",", "")) if re.fullmatch(r"[\d,]+(\.\d+)?", t) else None
            day = dt.date(int(m.group(3)), MONTHS.index(m.group(2)) + 1, int(m.group(1))).isoformat()
            out[day] = (num(c[1]), num(c[2]), num(c[3]))
        time.sleep(1)
    return sorted((d,) + v for d, v in out.items())


def pink_sheet(path, sheet, wanted, first_row):
    rows = list(openpyxl.load_workbook(path, read_only=True, data_only=True)[sheet].iter_rows(values_only=True))
    head = next(r for r in rows[:10] if r and any(isinstance(x, str) and x.strip() == wanted[0] for x in r))
    col = {str(x).strip(): k for k, x in enumerate(head) if x}
    updated = next((str(r[0]) for r in rows[:6] if r and isinstance(r[0], str) and r[0].startswith("Updated")), "")
    out = []
    for r in rows[first_row:]:
        if r and r[0] is not None:
            for name in wanted:
                v = r[col[name]]
                if isinstance(v, (int, float)):
                    out.append((str(r[0]), name, v))
    return out, updated


def main():
    edition = sys.argv[1]
    cfg = json.load(open(os.path.join(edition, "edition.json"), encoding="utf-8"))
    data = os.path.join(edition, "data")
    src = os.path.join(data, "source")
    os.makedirs(src, exist_ok=True)
    log = {"fetched_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"), "series": {}, "files": {}}

    with open(os.path.join(data, "daily.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "symbol", "close"])
        for s in cfg.get("yahoo", []):
            rows = yahoo(s)
            w.writerows((d, s, c) for d, c in rows)
            log["series"][s] = {"source": "Yahoo Finance, daily close", "first": rows[0][0], "last": rows[-1][0], "n": len(rows)}

    lme = cfg.get("lme_daily")
    if lme:
        rows = westmetall(lme["field"], lme["first_year"], dt.date.fromisoformat(cfg["date"]).year)
        with open(os.path.join(data, "lme_daily.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["date", "cash_usd_t", "three_month_usd_t", "stock_t"])
            w.writerows(rows)
        log["series"]["lme_daily"] = {"source": "London Metal Exchange prices and stocks as published by Westmetall, www.westmetall.com (" + lme["field"] + ")",
                                      "first": rows[0][0], "last": rows[-1][0], "n": len(rows)}

    for kind, sheets in (("monthly", [("Monthly Prices", "nominal", 6)]), ("annual", [("Annual Prices (Nominal)", "nominal", 8), ("Annual Prices (Real)", "real_2010", 8)])):
        url = cfg.get(f"worldbank_{kind}")
        if not url:
            continue
        path = os.path.join(src, f"worldbank-cmo-{kind}.xlsx")
        open(path, "wb").write(get(url))
        with open(os.path.join(data, f"worldbank_{kind}.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["period", "series", "basis", "value"])
            for sheet, basis, first in sheets:
                rows, updated = pink_sheet(path, sheet, cfg["worldbank_series"], first)
                w.writerows((p, n, basis, v) for p, n, v in rows)
                log["series"][f"worldbank_{kind}_{basis}"] = {"source": url, "sheet": sheet, "updated": updated, "last": rows[-1][0]}

    for name, url in cfg.get("files", {}).items():
        open(os.path.join(src, name), "wb").write(get(url))
        log["files"][name] = url

    json.dump(log, open(os.path.join(data, "fetched.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for k, v in log["series"].items():
        print(f'{k:<28} last {v["last"]}')


if __name__ == "__main__":
    main()
