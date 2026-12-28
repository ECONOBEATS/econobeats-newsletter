#!/usr/bin/env python3
"""The history of the EconoBeats Sentiment Index as one interactive page: the daily index since December 2005,
the S&P 500 below it, a table by year, what followed each state, and the readings the newsletter has printed.

    python3 scripts/sentiment_history.py editions/2026-12-28      # the edition whose data/sentiment_index.json is the newest

Reads   <edition>/data/sentiment_index.json   (scripts/sentiment_index.py; read only: nothing is written in the edition's folder)
        data/history/gspc.csv                 (S&P 500 daily closes, Yahoo Finance; scripts/rally_study.py downloads it)
        editions/*/data/sentiment_index.json  (only the reading each edition printed)
        template/sentiment_history.html
Writes  sentiment/econobeats-sentiment-index-istoric.html   (one file, no outside requests; open it in a browser)

The page is a working view for the editor, in Romanian. It is not part of an edition and nothing in it is published.
The whole history is computed today, with today's method, from the data of each day; before December 2026 no reading
was ever printed. The page says so.
"""
import csv
import glob
import json
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "sentiment", "econobeats-sentiment-index-istoric.html")
STATES = ("fear", "caution", "optimism", "euphoria")


def state(x):
    return 0 if x < 25 else 1 if x < 50 else 2 if x < 75 else 3


def main(edition_dir):
    s = json.load(open(os.path.join(edition_dir, "data", "sentiment_index.json")))
    dates = [x["date"] for x in s["history"]]
    score = [x["score"] for x in s["history"]]
    px = {r["date"]: float(r["close"]) for r in csv.DictReader(open(os.path.join(ROOT, "data", "history", "gspc.csv")))}
    spx, last = [], None
    for d in dates:                                       # the last known close stands in on a day the file lacks
        last = px.get(d, last)
        spx.append(round(last, 2) if last else None)

    years = []
    for y in sorted({d[:4] for d in dates}):
        vv = [(v, d) for v, d in zip(score, dates) if d[:4] == y]
        if len(vv) < 20:                                  # a year with a handful of sessions says nothing
            continue
        xs = [v for v, _ in vv]
        years.append({"y": y, "mean": round(statistics.mean(xs), 1), "min": min(vv), "max": max(vv),
                      "share": [round(100 * sum(state(v) == k for v in xs) / len(xs)) for k in range(4)]})

    a = s["analysis"]

    def row(r, share):
        return {"share": share, "up21": r["after_21d"]["higher_pct"], "med21": r["after_21d"]["median_pct"],
                "up252": r["after_252d"]["higher_pct"], "vol": r["next_month_volatility_pct"]}

    after = {k: row(a["after_each_state"][k], a["after_each_state"][k]["share_of_days_pct"]) for k in STATES}
    after["all"] = row(a["all_days"], 100)

    published = []                                        # what each edition printed: its own file, as it was written then
    for p in sorted(glob.glob(os.path.join(ROOT, "editions", "*", "data", "sentiment_index.json"))):
        e = json.load(open(p))
        published.append([os.path.basename(os.path.dirname(os.path.dirname(p))), e["as_of"], e["score"]])

    data = {"dates": dates, "score": score, "spx": spx, "years": years, "after": after, "asof": s["as_of"],
            "pct_below": a["share_of_days_at_or_below_now_pct"], "published": published}
    html = open(os.path.join(ROOT, "template", "sentiment_history.html")).read()
    assert html.count("/*DATA*/") == 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(html.replace("/*DATA*/", json.dumps(data, separators=(",", ":"))))
    print("index: %d days, %s to %s; last %.1f; editions: %s" % (len(dates), dates[0], dates[-1], score[-1],
          ", ".join("%s=%.0f" % (p[0], p[2]) for p in published)))
    print("wrote", OUT)


if __name__ == "__main__":
    main(sys.argv[1])
