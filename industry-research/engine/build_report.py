#!/usr/bin/env python3
"""Build an EconoBeats Industry Research edition: content + registries + computed data -> at most seven A4 pages.

    python3 industry-research/engine/build_report.py industry-research/editions/<edition>          # every content.<lang>.json
    python3 industry-research/engine/build_report.py industry-research/editions/<edition> en

Reads   <edition>/industry.json        what the edition is about (industry, geography, reference date, series, companies)
        <edition>/content.<lang>.json  the words of the seven pages; every figure is written as {name}
        <edition>/kpis.json            KPI registry: what each {name} is, where it comes from, how it is written
        <edition>/sources.json         source registry
        <edition>/sector.json          classification (GICS path, statistical codes) and related industries
        <edition>/images.json          image and licence registry (engine/commons.py writes it)
        <edition>/data/calc.json       everything computed (engine/calc.py), <edition>/data/charts/*.json chart datasets
        <edition>/data/manual.json     facts read by hand from a source, each with its source and date
Writes  <edition>/build/<slug>-<lang>.html, <edition>/build/pages/<lang>-<n>.png, <edition>/build/kpis.resolved.<lang>.json,
        <edition>/sources.md (sources by page, source registry, image and licence registry), <edition>/<slug>-<lang>.pdf

Nothing about one industry lives in this file or in the templates: the page system is the Market Outlook newsletter's
(Jinja2 -> HTML -> Chromium, scripts/build.py and template/edition.css), extended to several pages. The build stops when a
figure is not in the registry, a source or an image is not registered, a page overflows, or the report is longer than
`max_pages` (engine/render.mjs).
"""
import datetime as dt
import glob
import json
import os
import subprocess
import sys

from jinja2 import Environment, FileSystemLoader

HERE = os.path.dirname(os.path.abspath(__file__))
IR = os.path.dirname(HERE)
ROOT = os.path.dirname(IR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from build import fill, fmt  # noqa: E402  the newsletter's text filling and number formatting (scripts/build.py)
import charts  # noqa: E402

MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "ro": ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie", "octombrie", "noiembrie", "decembrie"],
}
# how a figure is written: prefix, suffix, scale, sign; a suffix can differ by language
UNITS = {
    "num": {},
    "pct": {"suffix": "%"},
    "pct_s": {"suffix": "%", "sign": True},
    "pct_abs": {"suffix": "%", "abs": True},
    "pp": {"suffix": {"en": " points", "ro": " puncte"}, "sign": True},
    "pp_abs": {"suffix": {"en": " points", "ro": " puncte"}, "abs": True},
    "x": {"suffix": "x"},
    "usd": {"prefix": "$"},
    "usd_bn": {"prefix": "$", "suffix": {"en": "bn", "ro": " mld."}},
    "usd_k": {"prefix": "$", "scale": .001, "suffix": {"en": "k", "ro": " mii"}},
    "k_m": {"scale": .001, "suffix": {"en": " million", "ro": " milioane"}},      # thousands, written in millions
    "k_m_short": {"scale": .001, "suffix": {"en": "m", "ro": " mil."}},
    "k": {"suffix": {"en": "k", "ro": " mii"}},                                    # thousands, written as 786k
    "k_full": {"scale": 1000},                                                     # thousands, written in full: 786,000
    "months": {"suffix": {"en": " months", "ro": " luni"}},
}


def lookup(obj, path):
    for part in path.split("."):
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return obj


def month_text(iso, lang, short=False):
    y, m = int(iso[:4]), int(iso[5:7])
    name = MONTHS[lang][m - 1]
    if short:
        name = name[:3]
    day = f"{int(iso[8:10])} " if len(iso) >= 10 else ""
    return f"{day}{name} {y}"


class Figures(dict):
    """The figures of the text. A {name} is looked up in the KPI registry, formatted, and remembered as used."""

    def __init__(self, registry, calc, facts, lang, words):
        super().__init__()
        self.registry, self.calc, self.facts, self.lang, self.words = registry, calc, facts, lang, words
        self.used, self.resolved = [], {}

    def value(self, name):
        if name not in self.registry:
            raise SystemExit(f"figure {{{name}}} is not in kpis.json")
        e = self.registry[name]
        if "fact" in e:
            if e["fact"] not in self.facts:
                raise SystemExit(f"kpis.json: {name} points to the fact '{e['fact']}', missing from data/manual.json")
            fact = self.facts[e["fact"]]
            return fact["value"], e, [fact["source"]] if isinstance(fact["source"], str) else fact["source"], fact.get("as_of")
        try:
            v = lookup(self.calc, e["path"])
        except (KeyError, IndexError, TypeError):
            raise SystemExit(f"kpis.json: {name} points to '{e['path']}', missing from data/calc.json")
        src = e.get("source", [])
        return v, e, [src] if isinstance(src, str) else src, e.get("as_of")

    def __missing__(self, name):
        v, e, src, as_of = self.value(name)
        unit = e.get("unit", "num")
        if v is None:
            raise SystemExit(f"figure {{{name}}} has no value")
        if unit == "text":
            s = self.words.get(str(v), str(v))
        elif unit in ("month", "month_short", "date"):
            s = month_text(str(v), self.lang, short=(unit == "month_short"))
        else:
            u = {**UNITS[unit], **{k: e[k] for k in ("prefix", "suffix", "scale", "sign", "abs") if k in e}}
            x = float(v) * u.get("scale", 1)
            if "round_to" in e:                         # 687,970 written as 688,000
                x = round(x / e["round_to"]) * e["round_to"]
            if u.get("abs"):
                x = abs(x)
            suf = u.get("suffix", "")
            if isinstance(suf, dict):
                suf = suf.get(self.lang, suf["en"])
            s = u.get("prefix", "") + fmt(x, e.get("decimals", 0), self.lang, sign=u.get("sign", False)) + suf
        if name not in self.used:
            self.used.append(name)
        self.resolved[name] = {"text": s, "value": v, "label": e.get("label", ""), "as_of": as_of, "sources": src,
                               "from": e.get("path") or ("manual: " + e["fact"])}
        self[name] = s
        return s


def build(edition_dir, lang):
    edition_dir = os.path.abspath(edition_dir)
    J = lambda *p: json.load(open(os.path.join(edition_dir, *p), encoding="utf-8"))
    cfg, calc, registry, sources, sector, images = J("industry.json"), J("data", "calc.json"), J("kpis.json"), J("sources.json"), J("sector.json"), J("images.json")
    manual = J("data", "manual.json") if os.path.exists(os.path.join(edition_dir, "data", "manual.json")) else {}
    raw = J(f"content.{lang}.json")
    def strings(o):
        if isinstance(o, str):
            yield o
        elif isinstance(o, dict):
            for v in o.values():
                yield from strings(v)
        elif isinstance(o, list):
            for v in o:
                yield from strings(v)
    if any("[[" in t for t in strings(raw)):
        raise SystemExit("the content still has text marked [[to be researched]]")
    words = raw.get("words", {})
    max_pages = cfg.get("max_pages", 7)
    if len(raw["pages"]) > max_pages:
        raise SystemExit(f"{len(raw['pages'])} pages in the content, the report may have at most {max_pages}")

    out_dir = os.path.join(edition_dir, "build")
    os.makedirs(os.path.join(out_dir, "pages"), exist_ok=True)
    rel = os.path.relpath(ROOT, out_dir)
    rel_ed = os.path.relpath(edition_dir, out_dir)

    figs = Figures(registry, calc, manual.get("facts", {}), lang, words)
    meta = fill(raw["meta"], figs)
    figs.used.clear()
    pages, state = [], {"page": None}
    for p in raw["pages"]:
        figs.used.clear()
        for k in list(figs.keys()):                       # forget the cache so that each page records its own figures
            del figs[k]
        page = fill(p, figs)
        page["_src"] = []
        for name in figs.used:
            for s in figs.resolved[name]["sources"]:
                if s not in page["_src"]:
                    page["_src"].append(s)
        if any("path" in registry[n] for n in figs.used):
            page["_calc"] = True
        page["_photos"] = []
        pages.append(page)

    def add_source(ids):
        for s in ids:
            if s not in sources:
                raise SystemExit(f"source '{s}' is not in sources.json")
            if s not in state["page"]["_src"]:
                state["page"]["_src"].append(s)

    def start(i):
        state["page"] = pages[i]
        add_source(pages[i].get("sources", []))
        return ""

    def chart(obj, width_mm, height_mm=None):
        """Draw the chart a block of content names; its sources join the page's footer."""
        path = os.path.join(edition_dir, "data", "charts", obj["chart"] + ".json")
        if not os.path.exists(path):
            raise SystemExit(f"chart dataset '{obj['chart']}' is missing (data/charts)")
        d = {**json.load(open(path)), **obj.get("options", {})}
        add_source(d.get("sources", []))
        state["page"]["_calc"] = True
        return charts.draw(d, obj.get("t", {}), lang, width_mm, height_mm)

    def img(key):
        """A registered image: its file and its credit. An image that is not in images.json stops the build."""
        if key not in images:
            raise SystemExit(f"image '{key}' is not in images.json (register it with engine/commons.py add)")
        im = images[key]
        if not im.get("commercial_use"):
            raise SystemExit(f"image '{key}': the registry does not allow commercial use")
        if key not in state["page"]["_photos"]:
            state["page"]["_photos"].append(key)
        return {"src": f"{rel_ed}/{im['file']}", "credit": im["credit"], "kind": im.get("kind", "photo")}

    def credits(page):
        """Author and licence of each photograph of the page, once each."""
        out = []
        for k in page["_photos"]:
            im = images[k]
            line = f"{im.get('author_short') or im['author']} ({im['licence']})"
            if line not in out:
                out.append(line)
        return out

    def source_names(page):
        names = [sources[s]["short"] for s in page["_src"] if not sources[s].get("internal")]
        if page.get("_calc"):
            names.append(words.get("econobeats_calc", "EconoBeats calculations"))
        return names

    def companies(symbols, cols):
        """Rows of a company table: the name and the columns asked for, formatted like the figures of the text."""
        rows = []
        for sym in symbols:
            c = calc["companies"][sym]
            cells = []
            for col in cols:
                v = c.get(col["key"])
                if v is None:
                    cells.append("n/a")
                    continue
                u = UNITS[col.get("unit", "num")]
                suf = u.get("suffix", "")
                suf = suf.get(lang, suf["en"]) if isinstance(suf, dict) else suf
                cells.append(u.get("prefix", "") + fmt(float(v) * u.get("scale", 1), col.get("decimals", 0), lang, sign=u.get("sign", False)) + suf)
            rows.append({"symbol": sym, "name": cfg.get("names", {}).get(sym, c.get("name", sym)), "cells": cells})
        add_source(["company_reports", "market_data"])
        state["page"]["_calc"] = True
        return rows

    env = Environment(loader=FileSystemLoader(os.path.join(IR, "template")), autoescape=False, trim_blocks=True, lstrip_blocks=True)
    env.globals.update(start=start, chart=chart, img=img, credits=credits, source_names=source_names, companies=companies)
    slug = f"econobeats-industry-research-{cfg['id']}"
    html = env.get_template("report.html.j2").render(
        lang=lang, meta=meta, pages=pages, cfg=cfg, sector=sector, words=words, calc=calc, n_pages=len(pages),
        css_href=f"{rel}/industry-research/template/report.css", logo_white=f"{rel}/brand/logo.png", logo_navy=f"{rel}/brand/logo-navy.png")
    html_path = os.path.join(out_dir, f"{slug}-{lang}.html")
    open(html_path, "w", encoding="utf-8").write(html)

    # what every figure of the text resolved to, and the source list, for the internal files
    figs.used.clear()
    fill(raw, figs)
    json.dump({k: figs.resolved[k] for k in sorted(figs.resolved)}, open(os.path.join(out_dir, f"kpis.resolved.{lang}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    unused = sorted(set(registry) - set(figs.resolved))
    write_sources_md(edition_dir, cfg, sources, pages, images, unused)

    pdf_path = os.path.join(edition_dir, f"{slug}-{lang}.pdf")
    subprocess.run(["node", os.path.join(HERE, "render.mjs"), html_path, pdf_path, os.path.join(out_dir, "pages", lang), str(max_pages)], check=True)
    from pypdf import PdfReader
    n = len(PdfReader(pdf_path).pages)
    if n > max_pages or n != len(pages):
        raise SystemExit(f"{pdf_path}: {n} pages for {len(pages)} page layouts; the limit is {max_pages}")
    return pdf_path


def write_sources_md(edition_dir, cfg, sources, pages, images, unused):
    o = [f"# Sources — {cfg['name']} ({cfg['geography']}), reference date {cfg['reference_date']}", "",
         "Written by engine/build_report.py from sources.json, images.json and the pages. Do not edit by hand.", "",
         "## Sources by page", ""]
    for i, p in enumerate(pages, 1):
        o.append(f"- Page {i}: " + "; ".join(sources[s]["short"] for s in p["_src"]) + ("" if not p["_photos"] else " | images: " + ", ".join(p["_photos"])))
    o += ["", "## Source registry", "", "| id | source | what | kind | link | retrieved |", "|---|---|---|---|---|---|"]
    for k, s in sources.items():
        o.append(f"| {k} | {s['name']} | {s.get('what', '')} | {s.get('kind', '')} | {s.get('url', '')} | {s.get('retrieved', '')} |")
    o += ["", "## Images", "", "| key | title | author | licence | commercial use | source page |", "|---|---|---|---|---|---|"]
    for k, im in images.items():
        o.append(f"| {k} | {im.get('title', '')} | {im.get('author', '')} | {im.get('licence', '')} | {'yes' if im.get('commercial_use') else 'no'} | {im.get('source_page', '')} |")
    if unused:
        o += ["", "## Figures in the registry that the report does not print", "", ", ".join(unused)]
    open(os.path.join(edition_dir, "sources.md"), "w", encoding="utf-8").write("\n".join(o) + "\n")


def main():
    edition_dir = sys.argv[1]
    langs = sys.argv[2:] or sorted(os.path.basename(p).split(".")[1] for p in glob.glob(os.path.join(edition_dir, "content.*.json")))
    for lang in langs:
        print("built", build(edition_dir, lang))


if __name__ == "__main__":
    main()
