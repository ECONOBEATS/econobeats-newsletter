#!/usr/bin/env python3
"""Download the data an edition is built from and save it next to the edition (the research dataset).

    python3 industry-research/engine/fetch_data.py industry-research/editions/<edition> [sales] [prices] [fundamentals] [quotes]

Everything is driven by <edition>/industry.json; nothing about one industry is written here.
Writes into <edition>/data/:
    sales_monthly.csv    the industry's sales series by month and region (sales_series in industry.json)
    prices_monthly.csv   month-end closes of the sector index, the broad index, the ETFs and every company, as far back as there is
    prices_daily.csv     daily closes of the same, last 2 years
    fundamentals.csv     annual, quarterly and trailing-12-month statement lines for every company (Yahoo Finance)
    quotes.json          price, market value, enterprise value and the analysts' estimates on the day of the download
    oecd_cli.csv         the OECD leading indicator behind the platform's Business Cycle indicator
    fetched.json         when each part was downloaded and from where
Every number printed in an edition is recomputed from these files (engine/calc.py); none is typed by hand.
"""
import csv
import datetime as dt
import http.cookiejar
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0"}
JAR = http.cookiejar.CookieJar()
OPENER = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(JAR))
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def get(url, tries=4):
    for k in range(tries):
        try:
            return OPENER.open(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception as e:
            if k == tries - 1:
                raise
            time.sleep(2 + 3 * k)


def symbols(cfg):
    out = [cfg["market_index"]["symbol"], cfg["broad_index"]["symbol"], *cfg.get("etfs", []), *cfg.get("extra_symbols", []),
           *[p["symbol"] for p in cfg.get("performance", {}).values()]]
    for layer in cfg["layers"]:
        out += layer["companies"]
    out += cfg.get("benchmark", [])
    return list(dict.fromkeys(out))


def companies(cfg):
    skip = set(cfg.get("etfs", [])) | set(cfg.get("extra_symbols", [])) | {p["symbol"] for p in cfg.get("performance", {}).values()}
    return [s for s in symbols(cfg) if not s.startswith("^") and s not in skip]


# ---------- the industry's sales series ----------

def sales_wsts(cfg, out_dir):
    """WSTS Historical Billings Report: the workbook linked from the WSTS page, sheet "Monthly Data"."""
    import openpyxl
    page = get(cfg["sales_series"]["page"]).decode("utf-8", "replace")
    link = re.search(r'href="([^"]+Historical-Billings-Report[^"]+\.xlsx)"', page).group(1)
    raw = get(link)
    open(os.path.join(out_dir, "source_" + os.path.basename(link)), "wb").write(raw)
    ws = openpyxl.load_workbook(io.BytesIO(raw), data_only=True)["Monthly Data"]
    rows, year = [], None
    for r in ws.iter_rows(values_only=True):
        if isinstance(r[0], (int, float)) and 1980 < r[0] < 2100:
            year = int(r[0])
        elif year and isinstance(r[0], str) and r[0].strip() in ("Americas", "Europe", "Japan", "Asia Pacific", "Worldwide"):
            for m in range(12):
                v = r[1 + m]
                if isinstance(v, (int, float)) and v > 0:
                    rows.append((f"{year}-{m + 1:02d}", r[0].strip(), round(v / 1e6, 4)))   # thousands -> billions of dollars
    rows.sort()
    with open(os.path.join(out_dir, "sales_monthly.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["month", "region", "sales_usd_bn"])
        w.writerows(rows)
    return {"source": link, "last_month": max(r[0] for r in rows if r[1] == "Worldwide")}


# ---------- prices ----------

def chart(symbol, rng, interval):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%s?range=%s&interval=%s" % (urllib.parse.quote(symbol), rng, interval)
    r = json.loads(get(url))["chart"]["result"][0]
    closes = r["indicators"]["quote"][0]["close"]
    adj = (r["indicators"].get("adjclose") or [{}])[0].get("adjclose") or closes
    return r["meta"], [(dt.datetime.fromtimestamp(t, dt.timezone.utc).date().isoformat(), c, a)
                       for t, c, a in zip(r["timestamp"], closes, adj) if c is not None]


def prices(cfg, out_dir):
    syms = symbols(cfg) + list(cfg.get("fx", {}).values())
    for name, rng, interval in (("prices_monthly.csv", "max", "1mo"), ("prices_daily.csv", "2y", "1d")):
        with open(os.path.join(out_dir, name), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["symbol", "date", "close", "adj_close"])
            for s in syms:
                try:
                    _, rows = chart(s, rng, interval)
                except Exception as e:
                    print("  no prices for", s, e)
                    continue
                w.writerows((s, d, round(c, 4), round(a, 4)) for d, c, a in rows)
                time.sleep(.25)
    return {"source": "Yahoo Finance chart API", "symbols": len(syms)}


# ---------- any monthly series of the industry, from a public table (industry.json: series) ----------

def _month(v, fmt=None):
    """A cell that names a month -> 'YYYY-MM' (a date, or text such as 'Oct-26p' with the statistical office's p/r marks)."""
    if isinstance(v, (dt.datetime, dt.date)):
        return v.strftime("%Y-%m")
    if isinstance(v, str):
        t = v.strip()
        for f in ([fmt] if fmt else []) + ["%b-%y", "%b %Y", "%Y-%m", "%m/%d/%Y", "%Y-%m-%d"]:
            for cut in (t, re.sub(r"[a-z()* ]+$", "", t)):
                try:
                    return dt.datetime.strptime(cut, f).strftime("%Y-%m")
                except ValueError:
                    pass
    return None


def _num(v):
    try:
        return float(str(v).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def series(cfg, out_dir):
    import openpyxl
    cache, rows, info = {}, [], {}
    for name, sp in cfg.get("series", {}).items():
        url = sp["url"]
        if url not in cache:
            raw = get(url)
            fn = "source_" + os.path.basename(urllib.parse.urlparse(url).path)
            open(os.path.join(out_dir, fn), "wb").write(raw)      # the file as published, kept beside the numbers taken from it
            cache[url] = raw
        raw, got = cache[url], {}
        if sp["adapter"] == "xlsx":
            ws = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)[sp["sheet"]]
            for r_ in ws.iter_rows(values_only=True):
                cells = [c for c in r_]
                m = _month(cells[sp.get("date_col", 0)], sp.get("date_format")) if cells else None
                v = _num(cells[sp["col"]]) if m and len(cells) > sp["col"] else None
                if m and v is not None:
                    got[m] = v * sp.get("scale", 1)
        elif sp["adapter"] == "csv":
            acc = {}
            for r_ in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
                m, v = _month(r_.get(sp["date_col"]), sp.get("date_format")), _num(r_.get(sp["value_col"]))
                if m and v is not None:
                    acc.setdefault(m, []).append(v * sp.get("scale", 1))
            for m, vs in acc.items():
                got[m] = vs[-1] if sp.get("to_monthly") == "last" else sum(vs) / len(vs)
        else:
            raise SystemExit("unknown series adapter: " + sp["adapter"])
        if not got:
            raise SystemExit("series %s: nothing read from %s" % (name, url))
        rows += [(name, m, round(v, 4)) for m, v in sorted(got.items())]
        info[name] = {"url": url, "months": len(got), "first": min(got), "last": max(got)}
    with open(os.path.join(out_dir, "series.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["series", "month", "value"])
        w.writerows(rows)
    return {"source": "public tables named in industry.json", "series": info}


# ---------- company statements ----------

LINES = ["TotalRevenue", "OperatingRevenue", "CostOfRevenue", "GrossProfit", "ResearchAndDevelopment", "SellingGeneralAndAdministration",
         "OperatingIncome", "EBITDA", "TaxProvision", "PretaxIncome", "NetIncome", "DilutedEPS",
         "ReconciledDepreciation", "DepreciationAndAmortization", "OperatingCashFlow", "CapitalExpenditure", "FreeCashFlow",
         "RepurchaseOfCapitalStock", "CashDividendsPaid", "StockBasedCompensation",
         "Inventory", "TotalDebt", "CashCashEquivalentsAndShortTermInvestments", "StockholdersEquity", "InvestedCapital",
         "TotalAssets", "NetPPE", "TangibleBookValue", "InterestExpense", "AccountsReceivable", "DilutedAverageShares"]


def fundamentals(cfg, out_dir):
    rows = []
    for s in companies(cfg):
        for prefix in ("annual", "quarterly", "trailing"):
            types = ",".join(prefix + x for x in LINES)
            url = ("https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/%s?type=%s&period1=1262304000&period2=%d"
                   % (urllib.parse.quote(s), types, int(time.time())))
            try:
                res = json.loads(get(url))["timeseries"]["result"]
            except Exception as e:
                print("  no statements for", s, prefix, e)
                continue
            for item in res:
                t = item["meta"]["type"][0]
                for v in item.get(t) or []:
                    if v and v.get("reportedValue"):
                        rows.append((s, prefix, t[len(prefix):], v["asOfDate"], v.get("currencyCode", ""), v["reportedValue"]["raw"]))
            time.sleep(.3)
        print("  statements", s)
    rows.sort()
    with open(os.path.join(out_dir, "fundamentals.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["symbol", "period_type", "line", "period_end", "currency", "value"])
        w.writerows(rows)
    return {"source": "Yahoo Finance fundamentals time series", "companies": len(companies(cfg)), "rows": len(rows)}


# ---------- quotes and analysts' estimates on the day of the download ----------

def quotes(cfg, out_dir):
    try:
        get("https://fc.yahoo.com/", tries=1)
    except Exception:
        pass                                               # the page answers 404 but sets the session cookie
    crumb = get("https://query1.finance.yahoo.com/v1/test/getcrumb").decode()
    out = {}
    syms = symbols(cfg)
    for i in range(0, len(syms), 20):
        url = "https://query1.finance.yahoo.com/v7/finance/quote?symbols=%s&crumb=%s" % (urllib.parse.quote(",".join(syms[i:i + 20])), urllib.parse.quote(crumb))
        for q in json.loads(get(url))["quoteResponse"]["result"]:
            out[q["symbol"]] = {k: q.get(k) for k in ("shortName", "currency", "financialCurrency", "regularMarketPrice", "regularMarketTime", "marketCap",
                                                       "trailingPE", "forwardPE", "epsTrailingTwelveMonths", "epsForward", "epsCurrentYear",
                                                       "priceToBook", "fiftyTwoWeekHigh", "fiftyTwoWeekLow", "sharesOutstanding",
                                                       "trailingAnnualDividendYield")}
    for s in companies(cfg):
        url = ("https://query1.finance.yahoo.com/v10/finance/quoteSummary/%s?modules=earningsTrend,defaultKeyStatistics,financialData&crumb=%s"
               % (urllib.parse.quote(s), urllib.parse.quote(crumb)))
        try:
            r = json.loads(get(url))["quoteSummary"]["result"][0]
        except Exception as e:
            print("  no estimates for", s, e)
            continue
        raw = lambda d, k: (d.get(k) or {}).get("raw") if isinstance(d.get(k), dict) else d.get(k)
        ks, fd = r.get("defaultKeyStatistics", {}), r.get("financialData", {})
        out.setdefault(s, {}).update({
            "enterpriseValue": raw(ks, "enterpriseValue"), "enterpriseToRevenue": raw(ks, "enterpriseToRevenue"),
            "enterpriseToEbitda": raw(ks, "enterpriseToEbitda"), "totalDebt": raw(fd, "totalDebt"), "totalCash": raw(fd, "totalCash"),
            "estimates": [{"period": t.get("period"), "end": t.get("endDate"),
                           "revenue": raw(t.get("revenueEstimate", {}), "avg"), "revenue_growth": raw(t.get("revenueEstimate", {}), "growth"),
                           "eps": raw(t.get("earningsEstimate", {}), "avg"), "analysts": raw(t.get("revenueEstimate", {}), "numberOfAnalysts")}
                          for t in r.get("earningsTrend", {}).get("trend", [])],
        })
        time.sleep(.3)
    json.dump(out, open(os.path.join(out_dir, "quotes.json"), "w"), indent=1)
    return {"source": "Yahoo Finance quote and quoteSummary", "symbols": len(out)}


# ---------- the macro backdrop, read the way the platform reads it ----------

def macro(cfg, out_dir):
    """OECD composite leading indicator, amplitude adjusted: the series behind the platform's Business Cycle indicator
    (econobeats/updater/indicators/oecd_cli.R, same public OECD API, same series)."""
    area = cfg.get("macro", {}).get("oecd_cli_area", "USA")
    url = ("https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_CLI,/%s.M.LI...AA...H"
           "?startPeriod=1985-01&dimensionAtObservation=AllDimensions&format=csvfilewithlabels" % area)
    rows = [r for r in csv.DictReader(io.StringIO(get(url).decode("utf-8-sig")))
            if r["REF_AREA"] == area and r["MEASURE"] == "LI" and r["ADJUSTMENT"] == "AA" and re.match(r"^\d{4}-\d{2}$", r["TIME_PERIOD"])]
    rows.sort(key=lambda r: r["TIME_PERIOD"])
    with open(os.path.join(out_dir, "oecd_cli.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["month", "cli"])
        w.writerows((r["TIME_PERIOD"], r["OBS_VALUE"]) for r in rows)
    return {"source": "OECD SDMX API, DSD_STES@DF_CLI (%s, LI, amplitude adjusted)" % area, "last_month": rows[-1]["TIME_PERIOD"]}

def funds(cfg, out_dir):
    """The largest holdings of the funds that track the industry (industry.json: etfs), as the data vendor lists them."""
    try:
        get("https://fc.yahoo.com/", tries=1)
    except Exception:
        pass
    crumb = get("https://query1.finance.yahoo.com/v1/test/getcrumb").decode()
    out = {}
    for s in cfg.get("etfs", []):
        url = ("https://query1.finance.yahoo.com/v10/finance/quoteSummary/%s?modules=topHoldings,price,summaryDetail,fundProfile&crumb=%s"
               % (urllib.parse.quote(s), urllib.parse.quote(crumb)))
        r = json.loads(get(url))["quoteSummary"]["result"][0]
        raw = lambda d, k: (d.get(k) or {}).get("raw") if isinstance(d.get(k), dict) else d.get(k)
        th = r.get("topHoldings", {})
        hold = [{"symbol": h.get("symbol"), "name": h.get("holdingName"), "weight_pct": round(raw(h, "holdingPercent") * 100, 2)} for h in th.get("holdings", [])]
        out[s] = {"name": r.get("price", {}).get("longName"), "net_assets": raw(r.get("summaryDetail", {}), "totalAssets"),
                  "expense_ratio_pct": (lambda v: round(v * 100, 2) if v is not None else None)(raw((r.get("fundProfile", {}).get("feesExpensesInvestment") or {}), "annualReportExpenseRatio")),
                  "holdings": hold, "top3_pct": round(sum(h["weight_pct"] for h in hold[:3]), 1), "top10_pct": round(sum(h["weight_pct"] for h in hold[:10]), 1)}
        time.sleep(.3)
    json.dump(out, open(os.path.join(out_dir, "funds.json"), "w"), indent=1)
    return {"source": "Yahoo Finance quoteSummary (topHoldings)", "funds": len(out)}


PARTS = {"macro": macro, "sales": lambda c, o: sales_wsts(c, o) if c.get("sales_series") else {"skipped": "no sales_series in industry.json"}, "series": series, "prices": prices, "fundamentals": fundamentals, "quotes": quotes, "funds": funds}


def main():
    edition = os.path.abspath(sys.argv[1])
    cfg = json.load(open(os.path.join(edition, "industry.json")))
    out_dir = os.path.join(edition, "data")
    os.makedirs(out_dir, exist_ok=True)
    log_path = os.path.join(out_dir, "fetched.json")
    log = json.load(open(log_path)) if os.path.exists(log_path) else {}
    for part in (sys.argv[2:] or list(PARTS)):
        print("fetching", part)
        info = PARTS[part](cfg, out_dir)
        info["fetched_utc"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        log[part] = info
        json.dump(log, open(log_path, "w"), indent=1)
        print(" ", info)


if __name__ == "__main__":
    main()
