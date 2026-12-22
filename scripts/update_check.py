#!/usr/bin/env python3
"""Market Update, the mid-week report: is there a reason to write one, and the figures it may quote.

    python3 scripts/update_check.py updates/2026-12-22            # prints the triggers and the day's table
    python3 scripts/update_check.py updates/2026-12-22 --write    # also writes data/numbers.json
    python3 scripts/update_check.py --history                     # how often each trigger fired since 2003

The folder is named after the day the update is sent; it is about the last close before that day
(US session). Figures run from the Friday before to that close, so the chart marks the days since the
last Monday edition's prices. The data files are the ones scripts/fetch_data.py writes.

The price triggers are gate A of WORKFLOW.md, step 10: they say that something large happened, not that
an update is worth sending (gate B, the editor's three questions, decides that). Thresholds are set on
the history printed by --history, so that a calm year has a few trigger weeks and most weeks have none.
Never run it on a folder whose update was sent: it rewrites data/numbers.json.
"""
import csv
import datetime as dt
import json
import os
import sys
import urllib.request
from collections import Counter
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import week_numbers as wn  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DAY_MOVE = 3.0        # S&P 500 closes this many % up or down on the day
RUN3_FALL = 5.0       # S&P 500 loses this many % over three sessions (first time in RUN3_QUIET sessions)
RUN3_QUIET = 5
LOW_WINDOW = 126      # S&P 500 closes at its lowest of this many sessions (six months), first time in LOW_QUIET sessions
LOW_QUIET = 10
DRAWDOWNS = (10, 20)  # S&P 500 closes this many % below its record close, first time in DD_QUIET sessions
DD_QUIET = 63
VIX_LEVEL = 30.0      # the VIX closes at or above it, first time in VIX_QUIET sessions
VIX_QUIET = 21
VIX_JUMP = 35.0       # or rises this many % in a day
YIELD_MOVE = 20       # the US 10-year yield moves this many basis points in a day
# fires without a price move (checked by hand, WORKFLOW.md step 10): a central bank decides between meetings,
# trading is halted on a major exchange, a systemically important bank or a G7 government fails to pay


def triggers(days, spx, vix, y10, i):
    """The triggers that fire on session days[i]. `spx`, `vix`, `y10` are lists aligned with `days` (None = no value)."""
    out = []
    r1 = (spx[i] / spx[i - 1] - 1) * 100
    if abs(r1) >= DAY_MOVE:
        out.append(("day_move", "S&P 500 %+.2f%% on the day" % r1))
    run3 = lambda k: (spx[k] / spx[k - 3] - 1) * 100
    if run3(i) <= -RUN3_FALL and not any(run3(k) <= -RUN3_FALL for k in range(max(3, i - RUN3_QUIET), i)):
        out.append(("run3_fall", "S&P 500 %+.2f%% over three sessions" % run3(i)))
    is_low = lambda k: k >= LOW_WINDOW and spx[k] <= min(spx[k - LOW_WINDOW:k])
    if is_low(i) and not any(is_low(k) for k in range(max(0, i - LOW_QUIET), i)):
        out.append(("six_month_low", "S&P 500 closes at its lowest of the last %d sessions" % LOW_WINDOW))
    peak = lambda k: max(spx[:k + 1])
    dd = lambda k: (spx[k] / peak(k) - 1) * 100
    for th in DRAWDOWNS:
        if dd(i) <= -th and not any(dd(k) <= -th for k in range(max(0, i - DD_QUIET), i)):
            out.append(("drawdown_%d" % th, "S&P 500 closes %.1f%% below its record close" % -dd(i)))
    if vix[i] is not None and vix[i - 1] is not None:
        if vix[i] >= VIX_LEVEL and not any(v is not None and v >= VIX_LEVEL for v in vix[max(0, i - VIX_QUIET):i]):
            out.append(("vix_level", "VIX closes at %.1f" % vix[i]))
        if (vix[i] / vix[i - 1] - 1) * 100 >= VIX_JUMP:
            out.append(("vix_jump", "VIX %+.0f%% on the day" % ((vix[i] / vix[i - 1] - 1) * 100)))
    if y10[i] is not None and y10[i - 1] is not None and abs(y10[i] - y10[i - 1]) * 100 >= YIELD_MOVE - 1e-9:
        out.append(("yield_move", "US 10-year yield %+d bp on the day" % round((y10[i] - y10[i - 1]) * 100)))
    return out


# ---------- the update's numbers ----------

def bounds(update_dir):
    """(the Friday before the close the update is about, that close)."""
    sent = dt.date.fromisoformat(os.path.basename(os.path.normpath(update_dir)))
    spx = wn.load_daily(update_dir)["^GSPC"]
    # a row for a session still open is a price on the way, not a close: the data is downloaded during the day
    now = dt.datetime.now(ZoneInfo("America/New_York"))
    open_day = now.date() if now.time() < dt.time(16, 20) else None
    if open_day in spx and open_day < sent:
        print("NOTE: %s is still trading in New York; its row is ignored, download again after 16:20 ET" % open_day)
    close = max(d for d in spx if d < sent and d != open_day)
    start = close - dt.timedelta(days=(close.weekday() - 4) % 7 or 7)
    return start, close


def compute(update_dir):
    start, close = bounds(update_dir)
    n = wn.compute(update_dir, (start, close))
    daily, tsy = wn.load_daily(update_dir), wn.load_treasury(update_dir)
    days = sorted(d for d in daily["^GSPC"] if d <= close)
    spx = [daily["^GSPC"][d] for d in days]
    vix = [daily.get("^VIX", {}).get(d) for d in days]
    tnx = daily.get("^TNX", {})
    y10 = [tsy[d]["10 Yr"] if d in tsy else tnx.get(d) for d in days]  # official par yield; Yahoo's ^TNX where the file has no row
    i = len(days) - 1
    fired = triggers(days, spx, vix, y10, i)
    prev = days[i - 1]
    day = {}
    for sym, s in daily.items():
        if close in s and prev in s and not sym.startswith("ZQ"):
            day[sym] = {"close": round(s[close], 4), "prev_close": round(s[prev], 4),
                        "pct": round((s[close] / s[prev] - 1) * 100, 2), "diff": round(s[close] - s[prev], 4)}
    record = max(days, key=lambda d: daily["^GSPC"][d])   # the day of the S&P 500's record close
    for sym, row in day.items():
        if record in daily[sym]:
            row["since_spx_record_pct"] = round((daily[sym][close] / daily[sym][record] - 1) * 100, 2)
    # the lowest close of the six months before this one: the day it was made, for comparing the two days
    back = days[max(0, i - LOW_WINDOW):i]
    pl = min(back, key=lambda d: daily["^GSPC"][d])
    k = days.index(pl)
    below_record = lambda j: round((1 - spx[j] / max(spx[:j + 1])) * 100, 2)
    prior_low = {"date": pl.isoformat(), "level": round(spx[k], 2), "day_pct": round((spx[k] / spx[k - 1] - 1) * 100, 2),
                 "vix": vix[k], "y10": y10[k], "below_record_pct": below_record(k), "below": spx[i] < spx[k]}
    # the same measures at this close, and how much of the fall to that low has been won back since
    now = {"vix": vix[i], "y10": y10[i], "below_record_pct": below_record(i), "day_pct": round((spx[i] / spx[i - 1] - 1) * 100, 2)}
    rebound = None
    if spx[i] > spx[k]:
        rebound = {"pct": round((spx[i] / spx[k] - 1) * 100, 2), "half_level": round((spx[i] + spx[k]) / 2, 2),
                   "recovered_pct": round((spx[i] - spx[k]) / (max(spx[:k + 1]) - spx[k]) * 100, 1)}
    up = 0                                                # sessions in a row the S&P 500 has closed higher
    while i - up > 0 and spx[i - up] > spx[i - up - 1]:
        up += 1
    y10_higher = [d for j, d in enumerate(days[:i]) if y10[j] is not None and y10[i] is not None and y10[j] >= y10[i]]
    yields = {}
    for tenor in ("2 Yr", "10 Yr", "30 Yr"):
        if close in tsy and prev in tsy:
            yields[tenor] = {"level": tsy[close][tenor], "prev": tsy[prev][tenor],
                             "change_bp": round((tsy[close][tenor] - tsy[prev][tenor]) * 100)}
    # the next Fed meeting, the day before: same contract and same effective rate as facts.fed_next_meeting
    fed = n["facts"].get("fed_next_meeting")
    if fed and prev in daily.get(fed["contract"], {}):
        fed["hike_25bp_pct_day_before"] = round((100 - daily[fed["contract"]][prev] - fed["effr"]) / 0.25 * 100)
    lows = [d for d in days[:i] if daily["^GSPC"][d] <= spx[i]]
    funds = ("XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB", "XLRE", "XLC")
    n["update"] = {
        "sent": os.path.basename(os.path.normpath(update_dir)), "close": close.isoformat(), "previous_close": prev.isoformat(),
        "since": start.isoformat(), "fired": bool(fired), "triggers": [{"rule": k, "what": w} for k, w in fired],
        "day": day, "yields_day": yields,
        "prior_six_month_low": prior_low, "now": now, "rebound_from_prior_low": rebound, "spx_rises_in_a_row": up,
        "y10_highest_close_since": max(y10_higher).isoformat() if y10_higher else None,
        "y10_on_spx_record_day": y10[days.index(record)],
        "spx_two_sessions_pct": round((spx[i] / spx[i - 2] - 1) * 100, 2),
        "spx_lowest_close_since": max(lows).isoformat() if lows else None,
        "sector_funds_down": sum(1 for f in funds if f in day and day[f]["pct"] < 0),
        "sector_funds": {f: day[f]["pct"] for f in funds if f in day},
    }
    return n


# ---------- how often the triggers fired ----------

def fetch_dgs10(path):
    """The 10-year Treasury yield, daily, from FRED (series DGS10)."""
    req = urllib.request.Request("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10", headers={"User-Agent": "Mozilla/5.0"})
    rows = list(csv.reader(urllib.request.urlopen(req, timeout=60).read().decode().splitlines()))[1:]
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "yield"])
        w.writerows(r for r in rows if r[1] not in ("", "."))


def history(first_year=2003):
    hist = os.path.join(ROOT, "data", "history")
    if "--refresh" in sys.argv or not os.path.exists(os.path.join(hist, "dgs10.csv")):
        fetch_dgs10(os.path.join(hist, "dgs10.csv"))
    g = [(r["date"], float(r["close"])) for r in csv.DictReader(open(os.path.join(hist, "gspc.csv")))]
    days, spx = [d for d, _ in g], [c for _, c in g]
    v = {r["date"]: float(r["close"]) for r in csv.DictReader(open(os.path.join(ROOT, "data", "sentiment", "prices.csv")))
         if r["symbol"] == "^VIX"}
    y = {r["date"]: float(r["yield"]) for r in csv.DictReader(open(os.path.join(hist, "dgs10.csv")))}
    vix, y10 = [v.get(d) for d in days], [y.get(d) for d in days]
    first = next(k for k, d in enumerate(days) if d >= "%d-01-01" % first_year)
    # the running record is needed from the start of the file, the triggers only from `first`
    fired = {k: triggers(days, spx, vix, y10, k) for k in range(first, len(days))}
    years = sorted({d[:4] for d in days[first:]})
    rules = Counter(r for t in fired.values() for r, _ in t)
    print("since %s, to %s (%d sessions)" % (days[first], days[-1], len(days) - first))
    for r, c in rules.most_common():
        print("  %-14s %4d days  %.1f a year" % (r, c, c / len(years)))
    # a week counts when a trigger fires on a Monday-Thursday close: Friday's close goes into Monday's edition
    wd = lambda d: dt.date.fromisoformat(d).weekday()
    weeks = sorted({dt.date.fromisoformat(days[k]).isocalendar()[:2] for k, t in fired.items() if t and wd(days[k]) < 4})
    per_year = Counter(str(w[0]) for w in weeks)
    counts = sorted(per_year.get(yr, 0) for yr in years)
    print("weeks with a trigger on a Monday-Thursday close: %d in %d years; median year %d, calmest %d, busiest %d"
          % (len(weeks), len(years), counts[len(counts) // 2], counts[0], counts[-1]))
    print("  " + "  ".join("%s:%d" % (yr, per_year.get(yr, 0)) for yr in years))
    print("this year:")
    for k, t in fired.items():
        if t and days[k][:4] == years[-1]:
            print("  %s %s  %s" % (days[k], "Mon Tue Wed Thu Fri".split()[wd(days[k])], "; ".join(w for _, w in t)))
    return {"from": days[first], "to": days[-1], "rules": dict(rules), "weeks_per_year": {yr: per_year.get(yr, 0) for yr in years}}


def main():
    if "--history" in sys.argv:
        history()
        return
    update_dir = sys.argv[1]
    n = compute(update_dir)
    u = n["update"]
    print("update sent %s, about the close of %s (since the close of %s)" % (u["sent"], u["close"], u["since"]))
    print("GATE A: " + ("FIRED" if u["fired"] else "nothing fired: no update unless an event on the hand-checked list happened"))
    for t in u["triggers"]:
        print("  - %s  [%s]" % (t["what"], t["rule"]))
    for sym in ("^GSPC", "RSP", "^IXIC", "^RUT", "^VIX", "BZ=F", "DX-Y.NYB", "GC=F", "NVDA", "ORCL"):
        if sym in u["day"]:
            print("  %-9s %10.2f  %+6.2f%% on the day   %+6.2f%% since %s" % (sym, u["day"][sym]["close"], u["day"][sym]["pct"],
                  n["assets"][sym]["week_pct"], u["since"]))
    for t, r in u["yields_day"].items():
        print("  UST %-5s %.2f%%  %+d bp on the day" % (t, r["level"], r["change_bp"]))
    print("  sector funds down: %d of %d" % (u["sector_funds_down"], len(u["sector_funds"])))
    print("  fed:", n["facts"].get("fed_next_meeting"))
    print("  record:", n["facts"].get("spx_record_close"), "| lowest close since", u["spx_lowest_close_since"])
    if "--write" in sys.argv:
        path = os.path.join(update_dir, "data", "numbers.json")
        json.dump(n, open(path, "w"), indent=1)
        print("wrote", path)


if __name__ == "__main__":
    main()
