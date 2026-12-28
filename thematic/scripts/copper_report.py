"""The copper edition: the figures its text quotes and the charts it shows, from <edition>/data/study.json
(written by copper_study.py). build.py loads this module because the edition's edition.json names it ("module").

numbers(study, lang)  the {name} placeholders of content.<lang>.json, formatted for the language
charts(study, lang)   {name: svg}
"""
import datetime as dt

import charts as ch
from charts import BLUE, DARK, GREY, LIGHT, ORANGE, BLACK, SM, XS, fmt

MONTHS = {"ro": ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie", "octombrie", "noiembrie", "decembrie"],
          "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]}
COL, WIDE, NARROW, FULL = 90.5, 101.4, 79.6, 188.0     # widths in mm, as laid out by template/report.css


def day(iso, lang, year=True):
    d = dt.date.fromisoformat(iso)
    s = f"{d.day} {MONTHS[lang][d.month - 1]}"
    return f"{s} {d.year}" if year else s


def month(code, lang):                                  # "2026M10" -> "octombrie 2026"
    return f"{MONTHS[lang][int(code[5:]) - 1]} {code[:4]}"


def numbers(s, lang):
    p, st, ra, re_, mi = s["price"], s["stocks"], s["ratio"], s["records"], s["miners"]
    pct = lambda x, d=1, sign=False: fmt(x, d, lang, sign) + "%"
    cur = re_["current"]
    worse = p["nov_2026_largest_fall_since"]
    return {
        "rec": fmt(p["record"]["usd_t"], 0, lang), "rec_day": day(p["record"]["date"], lang), "rec_day_short": day(p["record"]["date"], lang, False),
        "now": fmt(p["last"]["usd_t"], 0, lang), "now_day": day(p["last"]["date"], lang), "now_day_short": day(p["last"]["date"], lang, False),
        "fall": pct(abs(p["last"]["pct_from_record"])), "fall_signed": pct(p["last"]["pct_from_record"]),
        "low": fmt(p["low_since"]["usd_t"], 0 if p["low_since"]["usd_t"] % 1 == 0 else 1, lang), "low_day": day(p["low_since"]["date"], lang, False),
        "y2025": pct(p["pct_2025"]), "y2026": pct(abs(p["pct_2026"])), "avg_2026_vs_2025": pct(p["avg_2026_vs_2025_pct"], 0),
        "nov": pct(abs(p["nov_2026_pct"])), "nov_since": month(worse[:4] + "M" + worse[5:], lang), "sep_days": pct(abs(p["sep_8_to_14_pct"])),
        "corr": fmt(st["this_year"]["corr"], 2, lang), "corr_prev": fmt(st["highest_before"]["corr"], 2, lang), "corr_prev_year": str(st["highest_before"]["year"]),
        "corr_mean": fmt(st["mean_before"], 2, lang), "corr_years": str(st["years"]), "corr_first": str(st["by_year"][0]["year"]),
        "ratio_rec": fmt(ra["record"]["value"], 2, lang), "ratio_rec_month": month(ra["record"]["month"], lang), "ratio_now": fmt(ra["last"]["value"], 2, lang),
        "ratio_now_month": month(ra["last"]["month"], lang), "ratio_mean": fmt(ra["mean_since_1960"], 2, lang),
        "ep_n": str(re_["n"]), "ep_median": fmt(re_["median_months_to_next_record"], 0, lang), "ep_half": str(re_["fell_more_than_half"]),
        "ep_up": str(re_["higher_after_12m"]), "ep_horizon": str(re_["horizon_months"]), "ep_within": str(re_["within_horizon"]),
        "ep_within_words": {"ro": {0: "niciodată nu", 1: "o singură dată"}, "en": {0: "never", 1: "only once"}}[lang].get(re_["within_horizon"], str(re_["within_horizon"])),
        "ep_cur_month": month(cur["record_month"], lang), "ep_cur_fall": pct(abs(cur["low_pct"])),
        "copx": pct(abs(mi["since_copper_record_pct"]["COPX"])), "metal_since": pct(abs(mi["copper_since_record_pct"])), "since_day": day(mi["since_date"], lang, False),
        "copx_beta": fmt(mi["copx_per_1pct_copper_weekly_since_2011"], 1, lang),
        "lme_stock_times": fmt(s["lme_stock"]["times_end_2025"], 1, lang),
    }


def _year_ticks(dates, years):
    out = []
    for y in years:
        i = next((k for k, d in enumerate(dates) if d.year == y), None)
        if i is not None:
            out.append((i, str(y)))
    return out


def charts(s, lang):
    t = {"ro": {"record": "Record", "mean": "media", "now": "acum", "months": "luni de la record", "rec100": "recordul = 100", "mean60": "media din 1960",
                "ny": "New York", "ldn": "Londra", "sh": "Shanghai", "world": "Cererea mondială de cupru rafinat", "ai_low": "centre de date, 2030 (AIE)", "ai_hi": "cu tot cu rețeaua lor (S&amp;P Global)",
                "switch": "de aici înlocuirea devine rentabilă"},
         "en": {"record": "Record", "mean": "average", "now": "now", "months": "months after the record", "rec100": "the record = 100", "mean60": "average since 1960",
                "ny": "New York", "ldn": "London", "sh": "Shanghai", "world": "World demand for refined copper", "ai_low": "data centres, 2030 (IEA)", "ai_hi": "with the grid that feeds them (S&amp;P Global)",
                "switch": "from here switching pays"}}[lang]
    out = {}
    p = s["price"]

    # 1. the price since 2024: blue, orange from the record on; the record and the last settlement are named
    daily = [(dt.date.fromisoformat(r["date"]), r["v"]) for r in p["daily"]]
    dates = [d for d, _ in daily]
    k = dates.index(dt.date.fromisoformat(p["record"]["date"]))
    pts = [(i, v) for i, (_, v) in enumerate(daily)]
    out["price"] = ch.lines(
        [{"pts": pts[:k + 1], "color": BLUE, "width": .5}, {"pts": pts[k:], "color": ORANGE, "width": .5, "end": fmt(daily[-1][1], 0, lang)}],
        COL, 66, "LME copper", xticks=_year_ticks(dates, (2024, 2025, 2026)),
        marks=[(k, daily[k][1], f'{t["record"]} <tspan font-weight="600">{fmt(daily[k][1], 0, lang)}</tspan>', BLACK, "above"),
               (len(daily) - 1, daily[-1][1], "", ORANGE, "right")], top_mm=7.5, right_mm=14)

    # 2. where copper goes
    out["uses"] = ch.hbars([(n, v, BLUE, f"{v}%") for n, v in USES[lang]], COL, "end uses", label_mm=53, value_mm=11, row_mm=7.4)

    # 3. data centres as a share of world demand: one bar, the two estimates marked on it (on the black card)
    W, H, o = ch._open(FULL - 11.2, 15, "data centres")
    x_of = lambda share: share / 10 * W                        # the bar shows the first 10% of demand, to scale
    o.append(f'<rect x="0" y="40" width="{W}" height="34" rx="8" fill="#3A3F47"/>')
    o.append(f'<rect x="0" y="40" width="{x_of(3.9):.1f}" height="34" rx="8" fill="#7B818B"/>')
    o.append(f'<rect x="0" y="40" width="{x_of(2):.1f}" height="34" rx="8" fill="{ORANGE}"/>')
    o.append(ch._text(0, 26, f'1–2%  {t["ai_low"]}', size=SM, fill="#fff", weight=600))
    o.append(ch._text(x_of(3.9), 26, f'≈4%  {t["ai_hi"]}', size=SM, fill="#fff", weight=600))
    o.append(ch._text(x_of(3.9), 74 + XS + 14, "4%", fill=DARK["ink2"], anchor="middle"))
    o.append(ch._text(x_of(2), 74 + XS + 14, "2%", fill=DARK["ink2"], anchor="middle"))
    o.append(ch._text(W, 74 + XS + 14, "10%", fill=DARK["ink2"], anchor="end"))
    o.append(ch._text(0, 74 + XS + 14, "0%", fill=DARK["ink2"]))
    o.append("</svg>")
    out["ai_share"] = "\n".join(o)

    # 4. ore grade in Chile, 5. the smelters' fee
    g = GRADE
    out["grade"] = ch.vbars([v for _, v in g], [str(y) for y, _ in g], NARROW, 42, "ore grade", [GREY] * (len(g) - 1) + [ORANGE],
                            texts=[fmt(v, 2, lang) + "%" for _, v in g])
    out["fee"] = ch.vbars([v for _, v in FEE], [str(y) for y, _ in FEE], NARROW, 34, "treatment charge", [GREY, GREY, ORANGE],
                          texts=[fmt(v, 2 if v % 1 else 0, lang) for _, v in FEE])

    # 6. where the exchange stocks are (on the black card)
    W, H, o = ch._open(84, 15, "exchange stocks")
    x, parts = 0, [(65.3, t["ny"], ORANGE), (31.2, t["ldn"], "#7B818B"), (3.5, t["sh"], "#3A3F47")]
    for share, name, col in parts:
        w = share / 100 * (W - 8)
        o.append(f'<rect x="{x:.1f}" y="40" width="{w:.1f}" height="34" rx="8" fill="{col}"/>')
        if share > 10:
            o.append(ch._text(x, 26, f'{name} <tspan font-weight="600">{fmt(share, 1, lang)}%</tspan>', size=SM, fill="#fff"))
        else:
            o.append(ch._text(W, 74 + XS + 14, f'{name} {fmt(share, 1, lang)}%', fill=DARK["ink2"], anchor="end"))
        x += w + 4
    o.append("</svg>")
    out["stock_where"] = "\n".join(o)

    # 7. copper and the S&P 500 in the year: both start at 100
    ix = s["stocks"]["index_2026"]
    cu = [(dt.date.fromisoformat(r["date"]), r["v"]) for r in ix["copper"]]
    sp = {dt.date.fromisoformat(r["date"]): r["v"] for r in ix["spx"]}
    days = [d for d, _ in cu if d in sp]
    cu_d = dict(cu)
    first_of = lambda m: next(i for i, d in enumerate(days) if d.month >= m and d.year == days[-1].year)
    mt = {"ro": ["ian.", "apr.", "iul.", "oct."], "en": ["Jan", "Apr", "Jul", "Oct"]}[lang]
    out["vs_spx"] = ch.lines(
        [{"pts": [(i, sp[d]) for i, d in enumerate(days)], "color": BLACK, "width": .45, "end": fmt(sp[days[-1]], 0, lang)},
         {"pts": [(i, cu_d[d]) for i, d in enumerate(days)], "color": BLUE, "width": .5, "end": fmt(cu_d[days[-1]], 0, lang)}],
        COL, 35, "copper and the S&P 500", xticks=[(first_of(m), n) for m, n in zip((1, 4, 7, 10), mt)], hlines=[(100, "", LIGHT["rule"])], right_mm=10)

    # 8. how closely they moved, year by year
    by = s["stocks"]["by_year"]
    out["corr"] = ch.vbars([r["corr"] for r in by], [str(r["year"]) if r["year"] % 5 == 0 or r is by[0] else "" for r in by], COL, 35, "correlation by year",
                           [GREY] * (len(by) - 1) + [ORANGE], texts=[None] * (len(by) - 1) + [fmt(by[-1]["corr"], 2, lang)],
                           mean=(s["stocks"]["mean_before"], f'{t["mean"]} {fmt(s["stocks"]["mean_before"], 2, lang)}'))

    # 9. copper against aluminium since 1960
    r = s["ratio"]["series"]
    rp = [(i, x["v"]) for i, x in enumerate(r)]
    kmax = max(range(len(r)), key=lambda i: r[i]["v"])
    out["ratio"] = ch.lines(
        [{"pts": rp, "color": BLUE, "width": .4, "end": fmt(r[-1]["v"], 2, lang)}], WIDE, 35, "copper to aluminium",
        xticks=[(i, x["month"][:4]) for i, x in enumerate(r) if x["month"][4:] == "M01" and int(x["month"][:4]) % 10 == 0],
        hlines=[(s["ratio"]["mean_since_1960"], f'{t["mean60"]}: {fmt(s["ratio"]["mean_since_1960"], 2, lang)}', LIGHT["ink2"])],
        marks=[(kmax, r[kmax]["v"], f'<tspan font-weight="600">{fmt(r[kmax]["v"], 2, lang)}</tspan>', ORANGE, "left")],
        band=(3.5, 4.0, ORANGE), ymin=0.8, right_mm=11, top_mm=4)

    # 10. after a record and a fall of 15%: every earlier case in grey, this one in orange
    eps = s["records"]["episodes"]
    series = [{"pts": list(enumerate(e["path"])), "color": GREY, "width": .3} for e in eps if e["months_to_next_record"] is not None]
    cur = s["records"]["current"]
    series.append({"pts": list(enumerate(cur["path"])), "color": ORANGE, "width": .9})
    out["paths"] = ch.lines(series, WIDE, 55, "after a record", xticks=[(m, str(m)) for m in range(0, 61, 12)],
                            hlines=[(100, t["rec100"], LIGHT["ink2"])],
                            marks=[(len(cur["path"]) - 1, cur["path"][-1], f'{t["now"]} <tspan font-weight="600">{fmt(cur["path"][-1], 0, lang)}</tspan>', ORANGE, "right")],
                            ymin=30, ymax=112, right_mm=3, top_mm=3)
    return out


# Facts that are not computed here: read in the sources named in the edition's sources.md
USES = {  # ICSG World Copper Factbook 2026, p. 46 (IWCC): end use of copper, 2025, % of the total
    "ro": [("Construcții", 25), ("Bunuri de consum și electronice", 22), ("Rețele de energie și telecom", 18), ("Transport", 15), ("Echipamente industriale", 11), ("Altele", 9)],
    "en": [("Building construction", 25), ("Consumer goods and electronics", 22), ("Power and telecom networks", 18), ("Transport", 15), ("Industrial equipment", 11), ("Other", 9)],
}
GRADE = [(2000, 1.29), (2005, 1.05), (2015, 0.69), (2025, 0.58)]   # Chile, copper in the ore processed, %: CESCO, 30 Oct 2026, on Cochilco's yearbook
FEE = [(2024, 80), (2025, 21.25), (2026, 0)]                        # yearly benchmark treatment charge, USD per tonne of concentrate: Reuters
