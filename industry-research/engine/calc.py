#!/usr/bin/env python3
"""Financial calculations of an edition: everything that is printed as a number or drawn in a chart.

    python3 industry-research/engine/calc.py industry-research/editions/<edition>

Reads   <edition>/industry.json, <edition>/data/*.csv|json (engine/fetch_data.py), <edition>/data/manual.json (figures read
        at their source by hand, each with its source and date)
Writes  <edition>/data/calc.json           every computed figure, with the inputs it came from (the KPI registry reads it)
        <edition>/data/charts/<name>.json  one dataset per chart (numbers only; the words are in content.<lang>.json)

Methods (documented in industry-research/METHODOLOGY.md):
- cycle phase: the rule of the platform's cycle indicators (level against trend x direction), applied to the industry's sales
- lead and lag: correlation of year-on-year changes at every lead from 0 to 12 months; only what is computed is reported
- company measures: from the statements as downloaded; currencies converted at the latest month-end rate
- what is priced in: a reverse discounted-cash-flow, solved for the growth of free cash flow that justifies today's value
Nothing here is specific to one industry: the tickers, layers and series come from industry.json.
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd

PHASES = ["Expansion", "Slowdown", "Contraction", "Recovery"]


def phase(level, slope):
    """econobeats/updater/indicators/oecd_cli.R: Expansion (level >= trend, rising), Slowdown (>= trend, not rising),
    Contraction (< trend, not rising), Recovery (< trend, rising)."""
    above, up = level >= 0, slope > 0
    return PHASES[0 if above and up else 1 if above else 2 if not up else 3]


def r(v, n=2):
    return None if v is None or (isinstance(v, float) and (math.isnan(v) or math.isinf(v))) else round(float(v), n)


# ---------- the industry's activity series: size, growth, cycle ----------

def load_series(d):
    p = os.path.join(d, "series.csv")
    if not os.path.exists(p):
        return {}
    s = pd.read_csv(p)
    return {n: g.set_index("month").value for n, g in s.groupby("series")}


def runs_below_zero(yoy, min_months):
    """Runs of months in which a year-on-year change is negative; a run still open at the end is returned apart."""
    runs, start, prev = [], None, None
    for m, v in yoy.dropna().items():
        if v < 0 and start is None:
            start = m
        if v >= 0 and start is not None:
            runs.append((start, prev))
            start = None
        prev = m
    n = lambda a, b: (pd.Period(b) - pd.Period(a)).n + 1
    closed = [(a, b) for a, b in runs if n(a, b) >= min_months]
    current = (start, prev) if start is not None and n(start, prev) >= min_months else None
    return closed, current


def cycle_block(w, agg="sum", min_run=3, trend="loglinear", ref_month=None):
    """Size, growth and cycle of one monthly series. agg: 'sum' for amounts of the month (sales), 'mean' for annual rates."""
    if ref_month:
        w = w[:ref_month]
    last = w.index[-1]
    f = (lambda x: x.sum()) if agg == "sum" else (lambda x: x.mean())
    year = w.groupby(w.index.str[:4]).apply(f)
    full = [y for y in year.index if (w.index.str[:4] == y).sum() == 12]
    ly, cy = full[-1], last[:4]
    months = int(last[5:])
    ytd, ytd_prev = f(w[w.index.str[:4] == cy]), f(w[(w.index.str[:4] == str(int(cy) - 1)) & (w.index.str[5:].astype(int) <= months)])
    cagr = lambda a_, b_: ((year[b_] / year[a_]) ** (1 / (int(b_) - int(a_))) - 1) * 100 if a_ in year.index else None
    m3 = w.rolling(3).mean()
    yoy = (m3 / m3.shift(12) - 1) * 100
    downturns, current = runs_below_zero(yoy, min_run)
    allruns = downturns + ([current] if current else [])
    ups = [(pd.Period(a1) - pd.Period(b0)).n - 1 for (a0, b0), (a1, b1) in zip(allruns[:-1], allruns[1:])]
    lens = [(pd.Period(b_) - pd.Period(a_)).n + 1 for a_, b_ in downturns]
    # cycle matrix: level = distance of the 3-month average from its own 10-year trend, fitted on past data only;
    # direction = change of that distance over three months
    if trend == "average":                               # for series without a growth trend (units built, rates)
        base = w.rolling(120).mean().shift(1)
        dev = ((m3 / base - 1) * 100).dropna()
    else:
        lg = np.log(m3.dropna())
        dev = pd.Series(index=lg.index, dtype=float)
        for i in range(120, len(lg)):
            k, c = np.polyfit(np.arange(120), lg.iloc[i - 120:i].values, 1)
            dev.iloc[i] = (lg.iloc[i] - (k * 120 + c)) * 100
        dev = dev.dropna()
    dirn = (dev - dev.shift(3)).dropna()
    dev = dev[dirn.index]
    # where the month sits on a stylised cycle: an angle from the level and the direction, each scaled by its own history
    # (0 = trough, a quarter turn = crossing the trend upwards, half a turn = peak); only for the drawing, never quoted as a number
    ang = lambda lv, dr, sl, sd: r(float(np.degrees(np.arctan2(dr / sd, -lv / sl)) % 360), 0)
    sl_, sd_ = float(dev.std()), float(dirn.std())
    trail = [{"month": m, "x": r(dev[m], 1), "y": r(dirn[m], 1), "phase": phase(dev[m], dirn[m]), "level": r(m3[m], 1),
              "base": r(m3[m] / (1 + dev[m] / 100) if trend == "average" else float(np.exp(np.log(m3[m]) - dev[m] / 100)), 1),
              "angle": ang(dev[m], dirn[m], sl_, sd_)} for m in dev.index]
    full_year = year[full]
    prev_rec = yoy[:str(int(cy) - 1) + "-12"]
    out = {
        "last_month": last, "last_value": r(w[last], 1), "last_full_year": ly, "last_full_year_value": r(year[ly], 1),
        "prev_full_year_value": r(year[full[-2]], 1), "last_full_year_growth_pct": r((year[ly] / year[full[-2]] - 1) * 100, 1),
        "ytd_year": cy, "ytd_months": months, "ytd_value": r(ytd, 1), "ytd_prev_value": r(ytd_prev, 1), "ytd_growth_pct": r((ytd / ytd_prev - 1) * 100, 1),
        "cagr_10y_pct": r(cagr(str(int(ly) - 10), ly), 1), "cagr_20y_pct": r(cagr(str(int(ly) - 20), ly), 1), "cagr_30y_pct": r(cagr(str(int(ly) - 30), ly), 1),
        "m3": r(m3[last], 1), "m3_year_ago": r(m3.iloc[-13], 1),
        "m3_yoy_pct": r(yoy[last], 1), "m3_yoy_3m_ago_pct": r(yoy.iloc[-4], 1), "m3_yoy_12m_ago_pct": r(yoy.iloc[-13], 1),
        "m3_yoy_prev_record_pct": r(prev_rec.max(), 1), "m3_yoy_prev_record_month": prev_rec.idxmax(),
        "peak_year": full_year.idxmax(), "peak_year_value": r(full_year.max(), 1), "trough_year": full_year.idxmin(), "trough_year_value": r(full_year.min(), 1),
        "average_all_years": r(full_year.mean(), 1), "first_year": full[0], "average_10y": r(full_year.iloc[-10:].mean(), 1),
        "last_vs_average_all_pct": r((m3[last] / full_year.mean() - 1) * 100, 1), "last_vs_peak_year_pct": r((m3[last] / full_year.max() - 1) * 100, 1),
        "downturns": downturns, "downturn_count": len(downturns), "downturn_months_median": int(np.median(lens)) if lens else None,
        "downturn_months_max": int(max(lens)) if lens else None,
        "current_downturn": {"from": current[0], "months": (pd.Period(last) - pd.Period(current[0])).n + 1} if current else None,
        "upcycle_months_median": int(np.median(ups)) if ups else None, "upcycle_months_max": int(max(ups)) if ups else None,
        "months_since_last_downturn": None if current or not downturns else int((pd.Period(last) - pd.Period(downturns[-1][1])).n),
        "last_downturn": downturns[-1] if downturns else None,
        "cycle_phase": trail[-1]["phase"], "cycle_level_pct": trail[-1]["x"], "cycle_direction_pp": trail[-1]["y"],
        "annual": {y: r(v, 1) for y, v in year.items() if y in full},
        "years_below_average_last_20": int((full_year.iloc[-20:] < full_year.mean()).sum()),
        "last_year_above_average": next((y for y in reversed(full) if year[y] >= full_year.mean()), None),
    }
    return out, w, m3, yoy, trail


def sales_regions(d, last):
    """The regional split of the last month, when the sales file carries regions (worldwide industries)."""
    p = os.path.join(d, "sales_monthly.csv")
    if not os.path.exists(p):
        return {}
    s = pd.read_csv(p)
    reg = s[s.month == last].set_index("region").sales_usd_bn
    return {"regions_last_month": {k: r(v, 1) for k, v in reg.items()},
            "regions_share_pct": {k: r(v / reg["Worldwide"] * 100, 0) for k, v in reg.items() if k != "Worldwide"}}


def transform(x, how):
    """How a series enters a comparison: its level, its change on a year earlier, or the year-on-year growth of its 3-month average."""
    if how == "level":
        return x
    if how == "diff12":
        return x - x.shift(12)
    if how == "yoy":
        return (x / x.shift(12) - 1) * 100
    m3 = x.rolling(3).mean()
    return (m3 / m3.shift(12) - 1) * 100                 # "yoy3"


def series_stats(S, ref_month):
    out = {}
    for n, x in S.items():
        x = x[:ref_month]
        m3 = x.rolling(3).mean()
        h = x[str(int(x.index[-1][:4]) - 25):]            # the last 25 years, for context
        out[n] = {"month": x.index[-1], "value": r(x.iloc[-1], 2), "prev": r(x.iloc[-2], 2), "m3": r(m3.iloc[-1], 2),
                  "year_ago": r(x.iloc[-13], 2), "m3_year_ago": r(m3.iloc[-13], 2),
                  "yoy_pct": r((x.iloc[-1] / x.iloc[-13] - 1) * 100, 1), "m3_yoy_pct": r((m3.iloc[-1] / m3.iloc[-13] - 1) * 100, 1),
                  "change_12m": r(x.iloc[-1] - x.iloc[-13], 2), "change_3m": r(x.iloc[-1] - x.iloc[-4], 2),
                  "percentile_25y": r((h < x.iloc[-1]).mean() * 100, 0), "avg_25y": r(h.mean(), 2),
                  "max_25y": r(h.max(), 2), "max_25y_month": h.idxmax(), "min_25y": r(h.min(), 2), "min_25y_month": h.idxmin(),
                  "lowest_since": next((m for m in reversed(x.index[:-1]) if x[m] <= x.iloc[-1]), None),
                  "highest_since": next((m for m in reversed(x.index[:-1]) if x[m] >= x.iloc[-1]), None),
                  "m3_lowest_since": next((m for m in reversed(m3.index[:-1]) if m3[m] <= m3.iloc[-1]), None)}
    return out


def performance(d, cfg):
    """Industry, parent sector and broad market on the same footing: total-return proxies (adjusted closes of funds, in
    the same currency), indexed to 100 three years before the reference date; returns over the usual horizons."""
    pf = cfg.get("performance")
    if not pf:
        return {}, None
    pm = pd.read_csv(os.path.join(d, "prices_monthly.csv"))
    pdl = pd.read_csv(os.path.join(d, "prices_daily.csv"))
    ref = cfg["reference_date"]
    y0 = str(int(ref[:4]) - 1) + "-12-31"
    out, lines = {}, {}
    for role, p in pf.items():
        dly = pdl[pdl.symbol == p["symbol"]].set_index("date").adj_close[:ref]
        mon = pm[pm.symbol == p["symbol"]].copy()
        mon["month"] = mon.date.str[:7]
        mon = mon.groupby("month").adj_close.last()[:ref[:7]]
        mon.iloc[-1] = dly.iloc[-1]                       # the reference month ends on the reference date
        last = dly.iloc[-1]
        y1 = (pd.Timestamp(ref) - pd.DateOffset(years=1)).strftime("%Y-%m-%d")
        m3y = (pd.Period(ref[:7]) - 36).strftime("%Y-%m")
        out[role] = {"symbol": p["symbol"], "name": p["name"], "as_of": dly.index[-1],
                     "ytd_pct": r((last / dly[:y0].iloc[-1] - 1) * 100, 1), "one_year_pct": r((last / dly[:y1].iloc[-1] - 1) * 100, 1),
                     "three_year_annualised_pct": r(((last / mon[m3y]) ** (1 / 3) - 1) * 100, 1) if m3y in mon.index else None,
                     "from_2y_high_pct": r((last / dly.max() - 1) * 100, 1), "high_2y_date": dly.idxmax()}
        lines[role] = (mon[m3y:] / mon[m3y] * 100) if m3y in mon.index else None
    for role in ("sector", "market"):
        if role in out and "industry" in out:
            for k in ("ytd_pct", "one_year_pct", "three_year_annualised_pct"):
                if out["industry"][k] is not None and out[role][k] is not None:
                    out["industry"]["vs_" + role + "_" + k.replace("_pct", "_pp")] = r(out["industry"][k] - out[role][k], 1)
    chart = None
    if all(v is not None for v in lines.values()):
        xs = list(lines["industry"].index)
        chart = {"kind": "lines", "x": xs, "height_mm": 40, "refs": [{"key": "start", "value": 100}],
                 "series": [{"key": "market", "values": [r(lines["market"].get(m), 1) for m in xs], "color": "ink"},
                            {"key": "sector", "values": [r(lines["sector"].get(m), 1) for m in xs], "color": "mute"},
                            {"key": "industry", "values": [r(lines["industry"].get(m), 1) for m in xs], "color": "blue", "width": 3.4}],
                 "sources": ["market_data"]}
    return out, chart


def lead_lag(a, b, max_lead=12):
    """Correlation of series a (leader) at month t with series b at month t + k, for k = 0..max_lead."""
    res = {}
    for k in range(0, max_lead + 1):
        j = pd.concat([a, b.shift(-k)], axis=1).dropna()
        res[k] = float(np.corrcoef(j.iloc[:, 0], j.iloc[:, 1])[0, 1])
    best = max(res, key=lambda k: res[k])
    return {"corr_by_lead": {k: r(v, 2) for k, v in res.items()}, "best_lead_months": best, "best_corr": r(res[best], 2),
            "corr_same_month": r(res[0], 2), "months": int(len(pd.concat([a, b], axis=1).dropna()))}


def turning_points(leader_yoy, yoy, downturns):
    """For each sales downturn: how many months before it the leader's year-on-year change had turned negative."""
    out = []
    for a, b in downturns:
        pa = pd.Period(a)
        win = leader_yoy[str(pa - 18):str(pa + 6)]
        neg = win[win < 0]
        if len(win) < 12:
            continue
        first = None
        for m in neg.index:                               # the start of the run of negative months that reaches the downturn
            run = leader_yoy[m:str(pa + 3)]
            if (run < 0).mean() > .7:
                first = m
                break
        out.append({"downturn_start": a, "leader_negative_from": first, "lead_months": (pa - pd.Period(first)).n if first else None})
    return out


# ---------- companies ----------

def company_tables(d, cfg):
    f = pd.read_csv(os.path.join(d, "fundamentals.csv"))
    q = json.load(open(os.path.join(d, "quotes.json")))
    pm = pd.read_csv(os.path.join(d, "prices_monthly.csv"))
    fx = {"USD": 1.0}
    for cur, sym in cfg.get("fx", {}).items():           # US dollars per unit of the currency, latest month-end
        v = pm[pm.symbol == sym].close.iloc[-1]
        fx[cur] = v if sym.startswith(cur) and not sym.startswith(cur + "=") else 1 / v
    def series(sym, kind, line):
        x = f[(f.symbol == sym) & (f.period_type == kind) & (f.line == line)].sort_values("period_end")
        if not len(x) and line == "TotalRevenue":         # the source does not always carry total revenue: operating revenue, or gross profit + cost of revenue
            x = f[(f.symbol == sym) & (f.period_type == kind) & (f.line == "OperatingRevenue")].sort_values("period_end")
            if not len(x):
                gp = series(sym, kind, "GrossProfit")
                cg = series(sym, kind, "CostOfRevenue")
                return (gp + cg).dropna()
        x = x.drop_duplicates("period_end", keep="last")
        x.attrs["currency"] = x.currency.iloc[-1] if len(x) else None
        out = x.set_index("period_end").value
        out.attrs["currency"] = x.attrs["currency"]
        return out
    def trailing(sym, line):
        x = series(sym, "trailing", line)
        cur = f[(f.symbol == sym) & (f.period_type == "trailing")].currency
        return (float(x.iloc[-1]), cur.iloc[-1], x.index[-1]) if len(x) else (None, None, None)
    annual = lambda sym, line: series(sym, "annual", line)
    quarterly = lambda sym, line: series(sym, "quarterly", line)
    rows = {}
    for layer in cfg["layers"]:
        for sym in layer["companies"]:
            rev, cur, end = trailing(sym, "TotalRevenue")
            if rev is None:
                continue
            g = lambda line: trailing(sym, line)[0]
            op, gp, ni, capex, fcf, da, tax, pretax = (g(x) for x in ("OperatingIncome", "GrossProfit", "NetIncome", "CapitalExpenditure", "FreeCashFlow", "ReconciledDepreciation", "TaxProvision", "PretaxIncome"))
            rd, sga, cogs = g("ResearchAndDevelopment"), g("SellingGeneralAndAdministration"), g("CostOfRevenue")
            ebitda = (op or 0) + (da or 0)
            ar = annual(sym, "TotalRevenue")
            ic = annual(sym, "InvestedCapital")
            qd = quarterly(sym, "TotalDebt"); qc = quarterly(sym, "CashCashEquivalentsAndShortTermInvestments")
            qi = quarterly(sym, "Inventory"); qcogs = quarterly(sym, "CostOfRevenue"); qrev = quarterly(sym, "TotalRevenue")
            qe = quarterly(sym, "StockholdersEquity")
            equity = float(qe.iloc[-1]) if len(qe) else None
            equity_avg = (equity + float(qe.iloc[-5])) / 2 if len(qe) >= 5 else equity
            qic = quarterly(sym, "InvestedCapital")
            debt, cash = (float(qd.iloc[-1]) if len(qd) else 0.0), (float(qc.iloc[-1]) if len(qc) else 0.0)
            taxrate = min(max((tax or 0) / pretax, 0), .35) if pretax and pretax > 0 else .15
            invested = float(qic.iloc[-1]) if len(qic) else (float(ic.iloc[-1]) if len(ic) else None)
            invested_prev = float(qic.iloc[0]) if len(qic) > 3 else invested
            avg_ic = (invested + invested_prev) / 2 if invested else None
            k = fx.get(cur, 1.0)
            qq = q.get(sym, {})
            mcap_usd = (qq.get("marketCap") or 0) * fx.get(qq.get("currency", "USD"), 1.0)
            est = {e["period"]: e for e in qq.get("estimates", [])}
            doi = (float(qi.iloc[-1]) / float(qcogs.iloc[-1]) * 91.25) if len(qi) and len(qcogs) and qcogs.iloc[-1] else None
            doi_prev = (float(qi.iloc[-5]) / float(qcogs.iloc[-5]) * 91.25) if len(qi) >= 5 and len(qcogs) >= 5 else None
            yoy_q = (float(qrev.iloc[-1]) / float(qrev.iloc[-5]) - 1) * 100 if len(qrev) >= 5 else None
            rows[sym] = {
                "layer": layer["key"], "name": cfg["names"].get(sym, sym), "currency": cur, "ttm_end": end,
                "revenue_usd_bn": r(rev * k / 1e9, 1), "op_income_usd_bn": r((op or 0) * k / 1e9, 1), "net_income_usd_bn": r((ni or 0) * k / 1e9, 1),
                "gross_margin_pct": r(gp / rev * 100, 1) if gp else None, "op_margin_pct": r(op / rev * 100, 1) if op is not None else None,
                "net_margin_pct": r(ni / rev * 100, 1) if ni is not None else None,
                "rd_pct": r(rd / rev * 100, 1) if rd else None, "sga_pct": r(sga / rev * 100, 1) if sga else None,
                "cogs_pct": r(cogs / rev * 100, 1) if cogs else None, "da_pct": r(da / rev * 100, 1) if da else None,
                "tax_pct": r((tax or 0) / rev * 100, 1), "capex_pct": r(abs(capex) / rev * 100, 1) if capex else None,
                "fcf_margin_pct": r(fcf / rev * 100, 1) if fcf is not None else None, "fcf_usd_bn": r((fcf or 0) * k / 1e9, 1),
                "roic_pct": r(op * (1 - taxrate) / avg_ic * 100, 1) if (op and avg_ic and avg_ic > 0) else None,
                "net_debt_usd_bn": r((debt - cash) * k / 1e9, 1), "net_debt_to_ebitda": r((debt - cash) / ebitda, 1) if ebitda and ebitda > 0 else None,
                "revenue_growth_last_fy_pct": r((ar.iloc[-1] / ar.iloc[-2] - 1) * 100, 1) if len(ar) >= 2 else None,
                "revenue_growth_latest_q_yoy_pct": r(yoy_q, 1),
                "revenue_cagr_3y_pct": r(((ar.iloc[-1] / ar.iloc[-4]) ** (1 / 3) - 1) * 100, 1) if len(ar) >= 4 else None,
                "fy_end": ar.index[-1] if len(ar) else None,
                "est_growth_current_fy_pct": r(est["0y"]["revenue_growth"] * 100, 1) if est.get("0y", {}).get("revenue_growth") is not None else None,
                "est_growth_next_fy_pct": r(est["+1y"]["revenue_growth"] * 100, 1) if est.get("+1y", {}).get("revenue_growth") is not None else None,
                "est_fy_end": est.get("0y", {}).get("end"), "est_next_fy_end": est.get("+1y", {}).get("end"),
                "price": qq.get("regularMarketPrice"), "price_currency": qq.get("currency"),
                "market_cap_usd_bn": r(mcap_usd / 1e9, 0), "forward_pe": r(qq.get("forwardPE"), 1), "trailing_pe": r(qq.get("trailingPE"), 1),
                "ev_usd_bn": r(mcap_usd / 1e9 + (debt - cash) * k / 1e9, 0),
                "ev_to_sales": r((mcap_usd + (debt - cash) * k) / (rev * k), 1), "fcf_yield_pct": r((fcf or 0) * k / mcap_usd * 100, 1) if mcap_usd else None,
                "buybacks_usd_bn": r(abs(g("RepurchaseOfCapitalStock") or 0) * k / 1e9, 1), "dividends_usd_bn": r(abs(g("CashDividendsPaid") or 0) * k / 1e9, 1),
                "inventory_days": r(doi, 0), "inventory_days_year_ago": r(doi_prev, 0),
                "equity_usd_bn": r(equity * k / 1e9, 1) if equity else None,
                "roe_pct": r(ni / equity_avg * 100, 1) if (ni is not None and equity_avg and equity_avg > 0) else None,
                "price_to_book": r(mcap_usd / (equity * k), 2) if (equity and equity > 0 and mcap_usd) else None,
                "net_debt_to_capital_pct": r((debt - cash) / (debt - cash + equity) * 100, 0) if equity and (debt - cash + equity) > 0 else None,
                "payout_usd_bn": r((abs(g("RepurchaseOfCapitalStock") or 0) + abs(g("CashDividendsPaid") or 0)) * k / 1e9, 1),
                "payout_yield_pct": r((abs(g("RepurchaseOfCapitalStock") or 0) + abs(g("CashDividendsPaid") or 0)) * k / mcap_usd * 100, 1) if mcap_usd else None,
                "est_eps_growth_next_fy_pct": (lambda a_, b_: r((b_ / a_ - 1) * 100, 1) if a_ and b_ and a_ > 0 else None)(est.get("0y", {}).get("eps"), est.get("+1y", {}).get("eps")),
                "gross_margin_year_ago_pct": (lambda gq, rq: r(gq.iloc[-5] / rq.iloc[-5] * 100, 1) if len(gq) >= 5 and len(rq) >= 5 and rq.iloc[-5] else None)(quarterly(sym, "GrossProfit"), qrev),
                "gross_margin_latest_q_pct": (lambda gq, rq: r(gq.iloc[-1] / rq.iloc[-1] * 100, 1) if len(gq) and len(rq) and rq.iloc[-1] else None)(quarterly(sym, "GrossProfit"), qrev),
                "latest_q_end": qrev.index[-1] if len(qrev) else None,
                "high_52w": qq.get("fiftyTwoWeekHigh"), "from_52w_high_pct": r((qq.get("regularMarketPrice") / qq.get("fiftyTwoWeekHigh") - 1) * 100, 0) if qq.get("fiftyTwoWeekHigh") else None,
            }
    layers = []
    total_op = sum(v["op_income_usd_bn"] for v in rows.values())
    total_rev = sum(v["revenue_usd_bn"] for v in rows.values())
    for layer in cfg["layers"]:
        m = [v for v in rows.values() if v["layer"] == layer["key"]]
        if not m:
            continue
        rev, op = sum(v["revenue_usd_bn"] for v in m), sum(v["op_income_usd_bn"] for v in m)
        capex = sum((v["capex_pct"] or 0) * v["revenue_usd_bn"] / 100 for v in m)
        layers.append({"key": layer["key"], "companies": [v["name"] for v in m], "revenue_usd_bn": r(rev, 0), "op_income_usd_bn": r(op, 0),
                       "op_margin_pct": r(op / rev * 100, 0), "share_of_profit_pct": r(op / total_op * 100, 0), "share_of_revenue_pct": r(rev / total_rev * 100, 0),
                       "capex_pct": r(capex / rev * 100, 0)})
    agg = {"companies": len(rows), "revenue_usd_bn": r(total_rev, 0), "op_income_usd_bn": r(total_op, 0), "op_margin_pct": r(total_op / total_rev * 100, 0),
           "capex_usd_bn": r(sum((v["capex_pct"] or 0) * v["revenue_usd_bn"] / 100 for v in rows.values()), 0),
           "rd_usd_bn": r(sum((v["rd_pct"] or 0) * v["revenue_usd_bn"] / 100 for v in rows.values()), 0)}
    agg["capex_pct"] = r(agg["capex_usd_bn"] / total_rev * 100, 0)
    agg["rd_pct"] = r(agg["rd_usd_bn"] / total_rev * 100, 0)
    inv = [v for v in rows.values() if v["inventory_days"] and v["inventory_days_year_ago"]]
    agg["inventory_days_median"] = r(float(np.median([v["inventory_days"] for v in inv])), 0)
    agg["inventory_days_median_year_ago"] = r(float(np.median([v["inventory_days_year_ago"] for v in inv])), 0)
    agg["inventory_companies"] = len(inv)
    return rows, layers, agg, fx, f


# ---------- what is priced in ----------

def implied_growth(ev, fcf, years=10, discount=.10, terminal=.03):
    """The constant yearly growth of free cash flow over `years` that makes the discounted cash flows equal today's
    enterprise value; after that the cash flow grows at `terminal` for ever. Solved by bisection."""
    def value(g):
        cf, total = fcf, 0.0
        for t in range(1, years + 1):
            cf *= 1 + g
            total += cf / (1 + discount) ** t
        return total + cf * (1 + terminal) / (discount - terminal) / (1 + discount) ** years
    lo, hi = -.6, 1.5
    if value(lo) > ev or value(hi) < ev:
        return None
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if value(mid) < ev else (lo, mid)
    return (lo + hi) / 2


def implied_roe(price_to_book, discount=.10, terminal=.03):
    """For companies valued on their equity (builders, banks): the return on equity that, kept for ever with growth
    `terminal`, justifies today's price-to-book at a required return `discount`:  P/B = (ROE - g) / (r - g)."""
    return terminal + price_to_book * (discount - terminal)


def main():
    edition = os.path.abspath(sys.argv[1])
    d = os.path.join(edition, "data")
    cfg = json.load(open(os.path.join(edition, "industry.json")))
    an = cfg.get("analysis", {})
    mp = os.path.join(d, "manual.json")
    manual = json.load(open(mp)) if os.path.exists(mp) else {}
    os.makedirs(os.path.join(d, "charts"), exist_ok=True)
    charts = {}
    ref_month = cfg["reference_date"][:7]
    S = {n: x[:ref_month] for n, x in load_series(d).items()}
    for dv in an.get("derived", []):                                   # series computed from others (industry.json: analysis.derived)
        if dv["kind"] == "annuity":                                    # the monthly payment of a fixed-rate loan
            rate = S[dv["rate"]] / 1200
            principal = S[dv["price"]] * (1 - dv.get("down", 0)) if dv.get("price") else dv["principal"]
            n_ = dv.get("years", 30) * 12
            S[dv["name"]] = (principal * rate / (1 - (1 + rate) ** -n_)).dropna()
        elif dv["kind"] == "ratio":
            S[dv["name"]] = (S[dv["a"]] / S[dv["b"]] * dv.get("scale", 1)).dropna()
        elif dv["kind"] == "sum":                                      # terms: [[series, weight], ...]
            S[dv["name"]] = sum(S[a_] * w_ for a_, w_ in dv["terms"]).dropna()
        cfg.setdefault("series", {})[dv["name"]] = {"source": dv.get("sources", [None])[0], "sources": dv.get("sources", [])}

    # the series that carries the industry's cycle: a named series of industry.json, or the worldwide sales file
    if an.get("cycle_series"):
        cyc, w, m3, yoy, trail = cycle_block(S[an["cycle_series"]], an.get("cycle_aggregation", "sum"), an.get("min_downturn_months", 3), an.get("cycle_trend", "loglinear"))
        history, trail = trail, trail[-24:]
        cyc_source = cfg["series"][an["cycle_series"]].get("source")
    else:
        sm = pd.read_csv(os.path.join(d, "sales_monthly.csv"))
        cyc, w, m3, yoy, trail = cycle_block(sm[sm.region == "Worldwide"].set_index("month").sales_usd_bn, "sum", 3, "loglinear", ref_month)
        history, trail = trail, trail[-24:]
        cyc.update(sales_regions(d, cyc["last_month"]))
        cyc_source = cfg.get("sales_series", {}).get("source", "sales")
    size = None
    if an.get("size_series"):
        size = cycle_block(S[an["size_series"]], an.get("size_aggregation", "sum"), an.get("min_downturn_months", 3), "loglinear")[0]
    stats = series_stats(S, ref_month)

    # comparisons asked for in industry.json: does one series move before another?
    pairs = {}
    for p in an.get("lead_lag", []):
        a_ = transform(S[p["leader"]], p.get("leader_transform", "yoy3")) * (-1 if p.get("invert") else 1)
        b_ = transform(S[p["target"]], p.get("target_transform", "yoy3"))
        if p.get("from"):
            a_, b_ = a_[p["from"]:], b_[p["from"]:]
        pairs[p["name"]] = lead_lag(a_, b_, p.get("max_lead", 12)) | {k: p.get(k) for k in ("leader", "target", "leader_transform", "target_transform", "invert", "from")}

    # prices: the industry's share index against the industry's activity
    pm = pd.read_csv(os.path.join(d, "prices_monthly.csv"))
    pd_ = pd.read_csv(os.path.join(d, "prices_daily.csv"))
    def monthly(sym):
        x = pm[pm.symbol == sym].copy()
        x["month"] = x.date.str[:7]
        return x.groupby("month").close.last()
    idx_sym, broad_sym = cfg["market_index"]["symbol"], cfg["broad_index"]["symbol"]
    sox = monthly(idx_sym)[:ref_month]
    sox_yoy = (sox / sox.shift(12) - 1) * 100
    ll = lead_lag(sox_yoy[:cyc["last_month"]], yoy)
    tp = turning_points(sox_yoy, yoy, cyc["downturns"] + ([(cyc["current_downturn"]["from"], cyc["last_month"])] if cyc["current_downturn"] else []))
    leads = [t["lead_months"] for t in tp if t["lead_months"] is not None]
    dd = pd_[pd_.symbol == idx_sym].set_index("date").close[:cfg["reference_date"]]
    b = pd_[pd_.symbol == broad_sym].set_index("date").close[:cfg["reference_date"]]
    ytd0 = lambda x: x[x.index < cfg["reference_date"][:4] + "-01-01"].iloc[-1]
    market = {
        "index": cfg["market_index"]["name"], "index_close": r(dd.iloc[-1], 2), "index_close_date": dd.index[-1],
        "index_high": r(dd.max(), 2), "index_high_date": dd.idxmax(), "index_from_high_pct": r((dd.iloc[-1] / dd.max() - 1) * 100, 1),
        "index_record_month": sox.idxmax(), "index_from_record_pct": r((dd.iloc[-1] / sox.max() - 1) * 100, 1),
        "index_ytd_pct": r((dd.iloc[-1] / ytd0(dd) - 1) * 100, 1), "broad_ytd_pct": r((b.iloc[-1] / ytd0(b) - 1) * 100, 1),
        "broad_close": r(b.iloc[-1], 0), "index_yoy_pct": r(sox_yoy.iloc[-1], 1), "index_1y_low": r(dd[-252:].min(), 2),
        "lead_lag_index_vs_activity": ll, "turning_points": tp,
        "downturns_checked": len(tp), "index_turned_before": len([x for x in leads if x > 0]),
        "index_turned_same_or_after": len([x for x in leads if x <= 0]), "index_never_turned": len(tp) - len(leads),
        "index_lead_months_median": int(np.median([x for x in leads if x > 0])) if [x for x in leads if x > 0] else None,
    }
    perf, perf_chart = performance(d, cfg)
    if perf_chart:
        charts["performance"] = perf_chart

    # macro backdrop: the platform's Business Cycle reading (OECD leading indicator, same rule)
    macro = {}
    cp = os.path.join(d, "oecd_cli.csv")
    if os.path.exists(cp):
        cli = pd.read_csv(cp).set_index("month").cli
        slope = cli.diff()
        macro = {"business_cycle_phase": phase(cli.iloc[-1] - 100, slope.iloc[-1]), "cli": r(cli.iloc[-1], 2), "cli_slope": r(slope.iloc[-1], 3), "cli_month": cli.index[-1]}
        lv_, dr_ = (cli - 100).dropna(), slope.dropna()                 # the same angle as the industry's, for the drawing of the cycle
        macro["angle"] = r(float(np.degrees(np.arctan2(dr_.iloc[-1] / dr_.std(), -lv_.iloc[-1] / lv_.std())) % 360), 0)
        macro["activity_vs_cli"] = {"activity_leading": lead_lag(yoy, (cli - 100).reindex(yoy.index), 18),   # does the industry move before the economy?
                                    "cli_leading": lead_lag((cli - 100), yoy.reindex(cli.index), 18)}       # or the economy before the industry?
        ph = pd.Series([phase(a_ - 100, s_) for a_, s_ in zip(cli, slope.fillna(0))], index=cli.index)
        byp = pd.concat([yoy.rename("g"), ph.rename("ph")], axis=1).dropna().groupby("ph").g
        macro["activity_growth_median_by_business_cycle_phase_pct"] = {k: r(v, 1) for k, v in byp.median().items()}
        macro["months_by_phase"] = {k: int(v) for k, v in byp.count().items()}

    rows, layers, agg, fx, f = company_tables(d, cfg)

    # what is priced in, for the benchmark companies
    pi = an.get("priced_in") or an.get("reverse_dcf") or {}
    method = pi.get("method", "reverse_dcf")
    disc, term, yrs = pi.get("discount", .10), pi.get("terminal", .03), pi.get("years", 10)
    priced = {}
    for sym in cfg["benchmark"]:
        v = rows.get(sym)
        if not v:
            continue
        if method == "pb_roe":
            if v["price_to_book"] and v["roe_pct"] is not None:
                ir = implied_roe(v["price_to_book"], disc, term) * 100
                priced[sym] = {"name": v["name"], "price_to_book": v["price_to_book"], "roe_ttm_pct": v["roe_pct"], "implied_roe_pct": r(ir, 1),
                               "roe_minus_implied_pp": r(v["roe_pct"] - ir, 1)}
        elif v["fcf_usd_bn"] and v["fcf_usd_bn"] > 0:
            g = implied_growth(v["ev_usd_bn"], v["fcf_usd_bn"], yrs, disc, term)
            priced[sym] = {"name": v["name"], "ev_usd_bn": v["ev_usd_bn"], "fcf_ttm_usd_bn": v["fcf_usd_bn"],
                           "implied_fcf_growth_pct": r(g * 100, 1) if g is not None else None,
                           "fcf_multiple_in_10y": r((1 + g) ** yrs, 1) if g is not None else None,
                           "revenue_cagr_3y_pct": v["revenue_cagr_3y_pct"], "est_growth_next_fy_pct": v["est_growth_next_fy_pct"]}
    bench = [rows[s_] | {"symbol": s_} for s_ in cfg["benchmark"] if s_ in rows]
    med = lambda k: (lambda xs: r(float(np.median(xs)), 1) if xs else None)([v[k] for v in bench if v.get(k) is not None])
    tot = lambda k: r(sum(v[k] or 0 for v in bench), 1)
    valuation = {"benchmark_companies": len(bench), "benchmark_forward_pe_median": med("forward_pe"), "benchmark_trailing_pe_median": med("trailing_pe"),
                 "benchmark_price_to_book_median": med("price_to_book"), "benchmark_roe_median_pct": med("roe_pct"),
                 "benchmark_gross_margin_median_pct": med("gross_margin_pct"), "benchmark_op_margin_median_pct": med("op_margin_pct"),
                 "benchmark_from_52w_high_median_pct": med("from_52w_high_pct"),
                 "benchmark_net_debt_to_capital_median_pct": med("net_debt_to_capital_pct"), "benchmark_payout_yield_median_pct": med("payout_yield_pct"),
                 "benchmark_est_growth_next_fy_median_pct": med("est_growth_next_fy_pct"), "benchmark_est_growth_current_fy_median_pct": med("est_growth_current_fy_pct"), "benchmark_est_eps_growth_next_fy_median_pct": med("est_eps_growth_next_fy_pct"),
                 "benchmark_revenue_growth_latest_q_median_pct": med("revenue_growth_latest_q_yoy_pct"),
                 "benchmark_gross_margin_latest_q_median_pct": med("gross_margin_latest_q_pct"), "benchmark_gross_margin_year_ago_median_pct": med("gross_margin_year_ago_pct"),
                 "benchmark_inventory_days_median": med("inventory_days"),
                 "benchmark_market_cap_usd_bn": tot("market_cap_usd_bn"), "benchmark_revenue_usd_bn": tot("revenue_usd_bn"),
                 "benchmark_net_income_usd_bn": tot("net_income_usd_bn"), "benchmark_fcf_usd_bn": tot("fcf_usd_bn"),
                 "benchmark_buybacks_usd_bn": tot("buybacks_usd_bn"), "benchmark_dividends_usd_bn": tot("dividends_usd_bn"),
                 "priced_in": {"method": method, "discount": disc, "terminal": term, "years": yrs, "companies": priced}}
    if method == "pb_roe" and priced:
        valuation["implied_roe_median_pct"] = r(float(np.median([p["implied_roe_pct"] for p in priced.values()])), 1)
    if valuation["benchmark_net_income_usd_bn"]:
        valuation["benchmark_trailing_pe_aggregate"] = r(valuation["benchmark_market_cap_usd_bn"] / valuation["benchmark_net_income_usd_bn"], 1)
    # return on equity of the benchmark companies by fiscal year (median), to set today's figure against the recent past
    fa = pd.read_csv(os.path.join(d, "fundamentals.csv"))
    fa = fa[(fa.period_type == "annual") & fa.symbol.isin([v["symbol"] for v in bench])]
    piv = fa[fa.line.isin(["NetIncome", "StockholdersEquity"])].pivot_table(index=["symbol", "period_end"], columns="line", values="value").dropna()
    if len(piv):
        piv["roe"] = piv.NetIncome / piv.StockholdersEquity * 100
        piv["year"] = [e[:4] for _, e in piv.index]
        by = piv.groupby("year").roe.agg(["median", "count"])
        by = by[by["count"] >= max(3, len(bench) // 2)]
        valuation["benchmark_roe_by_year"] = {y: r(v, 1) for y, v in by["median"].items()}
        valuation["benchmark_roe_peak_year"] = by["median"].idxmax()
        valuation["benchmark_roe_peak_pct"] = r(by["median"].max(), 1)
        valuation["benchmark_payout_share_of_net_income_pct"] = r((valuation["benchmark_buybacks_usd_bn"] + valuation["benchmark_dividends_usd_bn"]) / valuation["benchmark_net_income_usd_bn"] * 100, 0)
    fp = os.path.join(d, "funds.json")
    funds = json.load(open(fp)) if os.path.exists(fp) else {}

    # ---------- chart datasets ----------
    main_src = [cyc_source] if cyc_source else []
    ann = (size or cyc)["annual"] if an.get("market_chart") == "size" else cyc["annual"]
    first = an.get("market_chart_from", 2000)
    labels = [y for y in ann if int(y) >= first]
    values = [ann[y] for y in labels]
    fc = manual.get("sales_forecast", {}).get("years", {})            # {"2026": value, ...}: the industry body's forecast
    if an.get("market_chart_ytd", False) and cyc["ytd_months"] < 12:   # the running year so far, drawn lighter
        fc = {cyc["ytd_year"]: cyc["ytd_value"], **fc}
    for y, v in sorted(fc.items()):
        labels.append(y); values.append(v)
    n0 = len(labels) - len(fc)
    hl = [labels.index(y) for y in an.get("market_chart_highlight", []) if y in labels]
    charts["market_size"] = {"kind": "columns", "labels": labels, "values": values, "forecast_from": n0, "decimals": an.get("market_chart_decimals", 0),
                             "unit_prefix": an.get("market_chart_prefix", "$"), "highlight": hl,
                             "label_idx": sorted(set(hl + [labels.index(cyc["last_full_year"])] + list(range(n0, len(labels))))),
                             "label_every": an.get("market_chart_label_every", 5), "height_mm": 46, "sources": main_src}
    span = an.get("cycle_chart_from", "1996-01")
    xs = [m for m in yoy.dropna().index if m >= span]
    charts["activity_growth"] = {"kind": "lines", "x": xs, "series": [{"key": "activity", "values": [r(yoy[m], 1) for m in xs], "color": "blue"}],
                                 "zero_line": True, "bands": [list(x) for x in cyc["downturns"] if x[1] >= span], "y_suffix": "%", "end_names": False,
                                 "height_mm": 40, "sources": main_src}
    span2 = an.get("lead_chart_from", "2008-01")
    xs2 = [m for m in yoy.dropna().index if m >= span2]
    xs2 += [m for m in sox_yoy.index if m > xs2[-1]]
    val = lambda se, m: r(se.get(m), 1) if m in se.index and not pd.isna(se.get(m)) else None
    charts["index_vs_activity"] = {"kind": "lines", "x": xs2, "zero_line": True, "y_suffix": "%", "height_mm": 44,
                                   "bands": [list(x) for x in cyc["downturns"] if x[1] >= span2], "sources": main_src + ["market_data"],
                                   "series": [{"key": "index", "values": [val(sox_yoy, m) for m in xs2], "color": "acc", "width": 2.8},
                                              {"key": "activity", "values": [val(yoy, m) for m in xs2], "color": "blue"}]}
    step_ = an.get("matrix_step_months", 3)                            # one point every quarter: the monthly path is too noisy to read
    thin = [p for i, p in enumerate(trail) if (len(trail) - 1 - i) % step_ == 0]
    charts["cycle_matrix"] = {"kind": "quadrant", "height_mm": 52, "sources": main_src,
                              "trail": [{"x": p["x"], "y": p["y"], "label": p["month"] if i in (0, len(thin) - 1) else None, "month": p["month"]} for i, p in enumerate(thin)]}
    # the cycle drawn two ways: the series against its trend, and a stylised cycle with the industry and the economy on it
    span3 = an.get("cycle_path_from", "2000-01")
    hist = [p for p in history if p["month"] >= span3]
    charts["cycle_path"] = {"kind": "gapline", "height_mm": 40, "sources": main_src, "x": [p["month"] for p in hist],
                            "values": [p["level"] for p in hist], "base": [p["base"] for p in hist],
                            "decimals": an.get("cycle_path_decimals", 0), "divide": an.get("cycle_path_divide", 1)}
    pins = [{"key": "industry", "angle": history[-1]["angle"], "phase": history[-1]["phase"], "accent": True}]
    if macro.get("angle") is not None:
        pins.append({"key": "economy", "angle": macro["angle"], "phase": macro["business_cycle_phase"]})
    charts["cycle_wave"] = {"kind": "wave", "height_mm": 40, "sources": main_src + (["oecd_cli"] if len(pins) > 1 else []), "pins": pins}
    # every downturn of the cycle series from its start: the 3-month average, 100 = the month before growth turned negative
    horizon = an.get("downturn_horizon_months", 36)
    paths, depth = [], []
    idx = list(m3.index)
    for a_, b_ in cyc["downturns"] + ([[cyc["current_downturn"]["from"], cyc["last_month"]]] if cyc["current_downturn"] else []):
        i0 = idx.index(a_) - 1
        if i0 < 0 or pd.isna(m3.iloc[i0]):
            continue
        seg = [r(m3.iloc[i0 + k] / m3.iloc[i0] * 100, 1) if i0 + k < len(idx) else None for k in range(horizon + 1)]
        end = min(idx.index(b_), len(idx) - 1)
        paths.append({"from": a_, "to": b_, "values": seg, "current": bool(cyc["current_downturn"]) and a_ == cyc["current_downturn"]["from"]})
        depth.append({"from": a_, "to": b_, "months": end - i0, "low_pct": r(m3.iloc[i0:end + 1].min() / m3.iloc[i0] * 100 - 100, 1)})
    past = [p for p in paths if not p["current"]]
    if past:
        med = [r(float(np.median([p["values"][k] for p in past if p["values"][k] is not None])), 1) for k in range(horizon + 1)]
        lows = sorted(x["low_pct"] for x, p in zip(depth, paths) if not p["current"])
        cyc["downturn_low_median_pct"], cyc["downturn_low_worst_pct"], cyc["downturn_low_mildest_pct"] = r(float(np.median(lows)), 1), lows[0], lows[-1]
        cyc["downturn_median_path_12m_pct"], cyc["downturn_median_path_24m_pct"] = r(med[12] - 100, 1), r(med[24] - 100, 1)
        cur = next((x for x, p in zip(depth, paths) if p["current"]), None)
        if cur:
            base_ = float(m3.iloc[idx.index(cyc["current_downturn"]["from"]) - 1])
            cyc["current_downturn"]["start_level"] = r(base_, 1)
            cyc["current_downturn"]["level_at_median_low"] = r(base_ * (1 + cyc["downturn_low_median_pct"] / 100), 1)
            cyc["current_downturn"]["low_pct"] = cur["low_pct"]
            cyc["current_downturn"]["milder_past_count"] = sum(1 for v in lows if v > cur["low_pct"])
        cyc["downturn_depths"] = depth
        worst = min(past, key=lambda p: min(v for v in p["values"] if v is not None))
        sers = [{"key": "p" + p["from"], "values": p["values"], "color": "mute", "width": 1.6, "dot": False} for p in past if p is not worst]
        sers += [{"key": "worst", "values": worst["values"], "color": "ink", "width": 2.4, "dot": False},
                 {"key": "median", "values": med, "color": "blue", "width": 3.4, "dot": False}]
        sers += [{"key": "now", "values": p["values"], "color": "acc", "width": 4} for p in paths if p["current"]]
        charts["downturn_paths"] = {"kind": "lines", "x": [str(k) for k in range(horizon + 1)], "x_numeric": True, "series": sers, "height_mm": 46,
                                    "refs": [{"key": "start", "value": 100}], "worst": [worst["from"], worst["to"]], "sources": main_src}
    charts["profit_pools"] = {"kind": "hbars", "suffix": "%", "row_mm": 4.7, "sources": ["company_reports"],
                              "rows": [{"key": l["key"], "value": l["op_margin_pct"], "note_key": l["key"], "highlight": l["key"] == an.get("own_layer")}
                                       for l in sorted(layers, key=lambda l: -l["op_margin_pct"]) if l["key"] not in an.get("pools_exclude", [])]}
    for key, sym in an.get("hundred", {}).items():
        v = rows[sym]
        other = v["cogs_pct"] - (v["da_pct"] or 0) if an.get("hundred_split_depreciation", {}).get(key) else None
        steps = [{"key": "revenue", "value": 100, "kind": "total"}]
        if other is not None:
            steps += [{"key": "depreciation", "value": v["da_pct"], "kind": "cost"}, {"key": "other_production", "value": r(other, 1), "kind": "cost"}]
        else:
            steps += [{"key": "production", "value": v["cogs_pct"], "kind": "cost"}]
        if v["rd_pct"]:
            steps += [{"key": "rd", "value": v["rd_pct"], "kind": "cost"}]
        steps += [{"key": "sga", "value": v["sga_pct"], "kind": "cost"}]
        rest = 100 - sum(s_["value"] for s_ in steps[1:]) - v["net_margin_pct"]
        steps += [{"key": "tax_other", "value": r(rest, 1), "kind": "cost"}, {"key": "profit", "value": v["net_margin_pct"], "kind": "profit"}]
        charts["hundred_" + key] = {"kind": "cascade", "steps": steps, "decimals": 0, "row_mm": 4.9, "company": v["name"], "ttm_end": v["ttm_end"], "sources": ["company_reports"]}
    sc = an.get("scatter", {})
    sx, sy = sc.get("x", "est_growth_next_fy_pct"), sc.get("y", "forward_pe")
    charts["valuation_scatter"] = {"kind": "scatter", "x_suffix": sc.get("x_suffix", "%"), "y_suffix": sc.get("y_suffix", "x"), "height_mm": 58,
                                   **{k: sc[k] for k in ("x_min", "y_min", "x_max", "y_max") if k in sc}, "sources": ["company_reports", "market_data"],
                                   "points": [{"key": v["symbol"], "x": v[sx], "y": v[sy], **sc.get("labels", {}).get(v["symbol"], {})}
                                              for v in bench if v.get(sx) is not None and v.get(sy) is not None]}
    for c in an.get("charts", []):                                     # charts of named series, as industry.json describes them
        if c["kind"] == "lines":
            xs_ = [m for m in sorted(set().union(*[set(S[se["series"]].index) for se in c["series"]])) if m >= c.get("from", "2000-01")]
            sers = []
            for se in c["series"]:
                tv = transform(S[se["series"]], se.get("transform", "level"))
                sers.append({"key": se["key"], "values": [val(tv, m) for m in xs_], **{k: se[k] for k in ("color", "width", "dash") if k in se}})
            refs = [{"key": q["key"], "value": stats[q["series"]][q["stat"]], **{k: q[k] for k in ("below", "align", "at") if k in q}} if "stat" in q else q for q in c.get("refs", [])]
            srcs = []
            for se in c["series"]:
                for q in cfg["series"][se["series"]].get("sources") or [cfg["series"][se["series"]].get("source")]:
                    if q and q not in srcs:
                        srcs.append(q)
            charts[c["name"]] = {"kind": "lines", "x": xs_, "series": sers, **{k: c[k] for k in ("zero_line", "y_suffix", "height_mm", "end_names", "y_min", "y_max", "marks") if k in c},
                                 "refs": refs, "bands": [list(x) for x in cyc["downturns"] if x[1] >= xs_[0]] if c.get("bands") else [], "sources": srcs}
        elif c["kind"] == "columns":
            x_ = cycle_block(S[c["series"]], c.get("aggregation", "mean"), 3, "average")[0]["annual"]
            labs = [y for y in x_ if int(y) >= c.get("from", 2000)]
            charts[c["name"]] = {"kind": "columns", "labels": labs, "values": [x_[y] for y in labs], "decimals": c.get("decimals", 0),
                                 "unit_prefix": c.get("prefix", ""), "label_every": c.get("label_every", 5), "height_mm": c.get("height_mm", 40),
                                 "label_idx": [len(labs) - 1], "sources": [cfg["series"][c["series"]].get("source")]}
    for name, ds in charts.items():
        json.dump(ds, open(os.path.join(d, "charts", name + ".json"), "w"), indent=1)
    for name, ds in (manual.get("charts") or {}).items():              # chart datasets typed from a source (each carries its source)
        json.dump(ds, open(os.path.join(d, "charts", name + ".json"), "w"), indent=1)

    out = {"reference_date": cfg["reference_date"], "cycle": cyc, "size": size, "series": stats, "lead_lag": pairs, "market": market,
           "performance": perf, "macro": macro, "companies": rows, "layers": {l["key"]: l for l in layers}, "aggregate": agg, "valuation": valuation,
           "funds": funds, "fx_usd_per_unit": {k: r(v, 6) for k, v in fx.items()}}
    json.dump(out, open(os.path.join(d, "calc.json"), "w"), indent=1)
    print("calc.json written;", len(charts), "chart datasets")


if __name__ == "__main__":
    main()
