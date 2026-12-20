"""Charts of EconoBeats Industry Research, drawn as SVG from data (never by hand, never as an image).

Every function takes the printed width of the figure in millimetres and draws its text at the page's small text size
(SMALL_PT), so a chart's labels print at the same size wherever the chart is placed. The look follows the Market Outlook
charts (scripts/build.py) and the brand: Geist, the blue of the logo for the data, the neon orange for the one thing the
chart is about, black and greys for context. Rules kept by every chart: one axis, thin marks, bars square at the baseline
and rounded at the data end, hairline solid grid, labels only where they say something, text in text colours.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from build import fmt  # noqa: E402  the number formatting of the newsletter (7,066.2 / 7.066,2)

SMALL_PT = 7.6
BLUE, ACC, INK, INK2, GRID, MUTE = "#1060D0", "#FF6A00", "#16181C", "#5A6069", "#E4E7EB", "#B9BEC6"
BLUE_SOFT = "#A9C6EF"                                   # the same blue, lighter: forecasts and context bars
PHASES = {"Expansion": "#3FA886", "Slowdown": "#C9A55A", "Contraction": "#C2575A", "Recovery": "#6E95C8"}  # platform palette
W = 1000                                                 # every chart is drawn 1000 units wide
HALO = ' paint-order="stroke" stroke="#fff" stroke-width="7" stroke-linejoin="round"'   # behind a label that may cross a line


class Svg:
    def __init__(self, width_mm, height_mm, label):
        self.u = W / width_mm                            # units per millimetre
        self.H = round(height_mm * self.u)
        self.fs = round(SMALL_PT / 72 * 25.4 * self.u, 1)
        self.k = max(1.0, self.u / (W / 93))              # a narrower chart is drawn with the same printed stroke as a 93 mm one
        self.label, self.o = label, []

    def mm(self, v):
        return v * self.u

    def tw(self, s, weight=400):                         # rough printed width of a text in Geist
        w = 0
        for ch in str(s):
            w += (.9 if ch in "%MWmw@" else .3 if ch in "ilIjtf.,:;' |!()-" else .62 if ch.isdigit() or ch.isupper() or ch in "$€+−=" else .56)
        return w * self.fs * (1.06 if weight >= 600 else 1)

    def text(self, x, y, s, anchor="start", weight=400, fill=INK2, size=None, extra=""):
        s = str(s).replace("&", "&amp;").replace("<", "&lt;")
        self.o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size or self.fs}" font-weight="{weight}" fill="{fill}"{extra}>{s}</text>')

    def line(self, x1, y1, x2, y2, stroke=GRID, w=1.6, dash=None, cap="butt"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{w * self.k:.2f}" stroke-linecap="{cap}"{d}/>')

    def rect(self, x, y, w, h, fill, rx=0, opacity=None, stroke=None):
        op = f' opacity="{opacity}"' if opacity is not None else ""
        st = f' stroke="{stroke}" stroke-width="1.6"' if stroke else ""
        self.o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{max(h, 0):.1f}" rx="{rx}" fill="{fill}"{op}{st}/>')

    def path(self, d, stroke=None, fill="none", w=3, dash=None, opacity=None):
        st = f' stroke="{stroke}" stroke-width="{w * self.k:.2f}" stroke-linejoin="round" stroke-linecap="round"' if stroke else ""
        da = f' stroke-dasharray="{dash}"' if dash else ""
        op = f' opacity="{opacity}"' if opacity is not None else ""
        self.o.append(f'<path d="{d}" fill="{fill}"{st}{da}{op}/>')

    def dot(self, x, y, r, fill, ring="#fff"):
        r = r * self.k
        self.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{ring}" stroke-width="{r * .45:.1f}"/>')

    def vbar(self, cx, y0, y1, bw, fill, opacity=None):
        """A column from the baseline y0 to the value y1: square at the baseline, rounded at the data end."""
        h = abs(y1 - y0)
        if h < 1:
            return
        r = min(bw * .28, h / 2, 7)
        x = cx - bw / 2
        if y1 < y0:
            d = f"M{x:.1f},{y0:.1f} V{y1 + r:.1f} q0,{-r} {r},{-r} h{bw - 2 * r:.1f} q{r},0 {r},{r} V{y0:.1f} z"
        else:
            d = f"M{x:.1f},{y0:.1f} V{y1 - r:.1f} q0,{r} {r},{r} h{bw - 2 * r:.1f} q{r},0 {r},{-r} V{y0:.1f} z"
        self.path(d, fill=fill, opacity=opacity)

    def hbar(self, x0, x1, cy, bh, fill, opacity=None):
        w = abs(x1 - x0)
        if w < 1:
            return
        r = min(bh * .3, w / 2, 7)
        y = cy - bh / 2
        if x1 > x0:
            d = f"M{x0:.1f},{y:.1f} H{x1 - r:.1f} q{r},0 {r},{r} v{bh - 2 * r:.1f} q0,{r} {-r},{r} H{x0:.1f} z"
        else:
            d = f"M{x0:.1f},{y:.1f} H{x1 + r:.1f} q{-r},0 {-r},{r} v{bh - 2 * r:.1f} q0,{r} {r},{r} H{x0:.1f} z"
        self.path(d, fill=fill, opacity=opacity)

    def out(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.H}" role="img" aria-label="{self.label}" '
                f'font-family="Geist, Arial, sans-serif">' + "\n".join(self.o) + "</svg>")


def nice_ticks(lo, hi, n=4):
    span = (hi - lo) or 1
    step = 10 ** math.floor(math.log10(span / n))
    for m in (1, 2, 2.5, 5, 10):
        if span / (step * m) <= n + .5:
            step *= m
            break
    t0 = math.floor(lo / step) * step
    ticks = []
    v = t0
    while v <= hi + step * .01:
        if v >= lo - step * .01:
            ticks.append(round(v, 10))
        v += step
    return ticks, step


def _dec(step):
    return 0 if step >= 1 else (1 if step >= .1 else 2)


# ---------- columns: a value per year (or quarter), forecasts lighter, one or two columns in orange ----------

def columns(d, t, lang, width_mm, height_mm):
    """d: {labels, values, forecast_from (index), highlight [indexes], label_idx [indexes], unit_prefix, unit_suffix, decimals}
    t: {aria, forecast_word}. Columns grow from zero; the grid is three or four hairlines."""
    s = Svg(width_mm, height_mm, t.get("aria", ""))
    vals, labels = d["values"], d["labels"]
    n = len(vals)
    ticks, step = nice_ticks(0, max(vals) * 1.04, 4)
    left = max(s.tw(fmt(tk, _dec(step), lang)) for tk in ticks) + 14
    right, top, bottom = 6, s.fs * 2.2, s.H - s.fs * 1.9
    hi = max(ticks[-1], max(vals))
    y = lambda v: bottom - v / hi * (bottom - top)
    for tk in ticks:
        s.line(left, y(tk), W - right, y(tk))
        s.text(left - 8, y(tk) + s.fs * .35, fmt(tk, _dec(step), lang), "end")
    seg = (W - left - right) / n
    bw = min(seg * .68, s.mm(3.4))
    ff = d.get("forecast_from", n)
    taken = []                                           # labels already written: (from, to) on the x axis
    for i in range(n - 1, -1, -1):
        v = vals[i]
        cx = left + seg * (i + .5)
        col = ACC if i in d.get("highlight", []) else (BLUE_SOFT if i >= ff else BLUE)
        s.vbar(cx, y(0), y(v), bw, col)
        if i in d.get("label_idx", []):
            txt = d.get("unit_prefix", "") + fmt(v, d.get("decimals", 0), lang) + d.get("unit_suffix", "")
            half = s.tw(txt, 600) / 2 + 4
            cxl = min(max(cx, left + half), W - half)
            if all(cxl + half < a or cxl - half > b for a, b in taken):
                peak = min(y(vals[j]) for j in range(n) if abs(left + seg * (j + .5) - cxl) < half + bw / 2)
                s.text(cxl, peak - s.fs * .5, txt, "middle", 600, INK)
                taken.append((cxl - half, cxl + half))
    every = d.get("label_every") or max(1, round(n / (W - left - right) * s.tw("2000") * 1.5))
    for i, lab in enumerate(labels):
        if (n - 1 - i) % every == 0:
            cx = min(left + seg * (i + .5), W - s.tw(lab) / 2 - 2)
            s.text(cx, s.H - s.fs * .35, lab, "middle")
    if ff < n and t.get("forecast_word"):
        s.text(W - right, s.fs * .9, t["forecast_word"], "end", 400, INK2)
        s.rect(W - right - s.tw(t["forecast_word"]) - s.fs * 1.2, s.fs * .2, s.fs * .8, s.fs * .8, BLUE_SOFT, rx=3)
    return s.out()


# ---------- lines over time ----------

def lines(d, t, lang, width_mm, height_mm):
    """d: {x: [ISO months or dates], series: [{key, values, color: blue|acc|ink|mute, width, dash}], zero_line, bands: [[x0, x1]],
           y_suffix, decimals, y_min, y_max, refs: [{value, key}], marks: [{x, series, key}]}
    t: {aria, names: {key: text}, refs: {key: text}}. Each line is named at its end; an end value is written for the first series."""
    s = Svg(width_mm, height_mm, t.get("aria", ""))
    xs = d["x"]
    n = len(xs)
    names = t.get("names", {})
    cols = {"blue": BLUE, "acc": ACC, "ink": INK, "mute": MUTE, "soft": BLUE_SOFT}
    allv = [v for se in d["series"] for v in se["values"] if v is not None]
    lo, hi = d.get("y_min", min(allv)), d.get("y_max", max(allv))
    ticks, step = nice_ticks(lo, hi, 4)
    lo, hi = min(lo, ticks[0]), max(hi, ticks[-1])
    endw = max([s.tw(names.get(se["key"], ""), 600) for se in d["series"]] + [0]) + 16 if d.get("end_names", True) else 12
    suf = d.get("y_suffix", "")
    left = max(s.tw(fmt(tk, _dec(step), lang) + suf) for tk in ticks) + 14
    right, top, bottom = max(endw, 12), s.fs * 1.1, s.H - s.fs * (3.1 if t.get("x_label") else 1.9)
    x = lambda i: left + i / (n - 1) * (W - left - right)
    y = lambda v: bottom - (v - lo) / (hi - lo) * (bottom - top)
    for a, b in d.get("bands", []):                     # shaded periods (for example the industry's downturns)
        ia, ib = max(0, _idx(xs, a)), min(n - 1, _idx(xs, b))
        s.rect(x(ia), top, x(ib) - x(ia), bottom - top, "#EEF1F4")
    for tk in ticks:
        zero = d.get("zero_line") and abs(tk) < 1e-9
        s.line(left, y(tk), W - right, y(tk), MUTE if zero else GRID, 2 if zero else 1.6)
        s.text(left - 8, y(tk) + s.fs * .35, fmt(tk, _dec(step), lang) + suf, "end")
    if d.get("x_numeric"):                              # x is a count (months since a start), not a date
        xv = [float(v) for v in xs]
        xt, _ = nice_ticks(xv[0], xv[-1], 6)
        for tk in xt:
            i = min(range(n), key=lambda k: abs(xv[k] - tk))
            s.text(x(i), bottom + s.fs * 1.25, fmt(tk, 0, lang), "middle")
        if t.get("x_label"):
            s.text(W - right, s.H - s.fs * .3, t["x_label"], "end", 400, INK2)
    else:
        years = sorted({v[:4] for v in xs})
        need = max(1, math.ceil(len(years) * s.tw("2000") * 1.5 / (W - left - right)))
        every = next((q for q in (1, 2, 4, 5, 10, 20, 25, 50) if q >= need), 50)
        last_x = -1e9
        for yr in years:
            if int(yr) % every == 0:
                i = next(k for k, v in enumerate(xs) if v[:4] == yr)
                if x(i) + s.tw(yr) < W - right + 2 and x(i) > last_x + s.tw(yr) * 1.4 and (i == 0 or xs[i][5:7] == "01" or len(years) > 6):
                    s.text(x(i), s.H - s.fs * .35, yr, "start")
                    last_x = x(i)
    for r in d.get("refs", []):                         # a named level (an average, a threshold): dashed, in the quiet text colour
        s.line(left, y(r["value"]), W - right, y(r["value"]), INK2, 2, "9 6")
        word = t.get("refs", {}).get(r["key"], "")
        below = r.get("below")
        ty = y(r["value"]) + s.fs * 1.15 if below else y(r["value"]) - s.fs * .45
        if r.get("at") is not None:                      # the name at a share of the plot's width, where the series leaves room
            s.text(left + r["at"] * (W - left - right), ty, word, "middle", 400, INK2, extra=HALO)
        elif r.get("align") == "end":
            s.text(W - right - 4, ty, word, "end", 400, INK2, extra=HALO)
        else:
            s.text(left + 6, ty, word, "start", 400, INK2, extra=HALO)
    ends = []
    for se in d["series"]:
        col = cols[se.get("color", "blue")]
        pts, runs = [], []
        for i, v in enumerate(se["values"]):
            if v is None:
                if pts:
                    runs.append(pts)
                pts = []
            else:
                pts.append((x(i), y(v)))
        if pts:
            runs.append(pts)
        for run in runs:
            s.path("M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in run), col, w=se.get("width", 3.4), dash=se.get("dash"), opacity=se.get("opacity"))
        ex, ey = runs[-1][-1]
        if se.get("dot", True):
            s.dot(ex, ey, 6.5, col)
        if names.get(se["key"]):
            ends.append([ey, se, col, ex])
    if d.get("end_names", True):
        ends.sort(key=lambda e: e[0])
        gap = s.fs * 1.15
        for k in range(1, len(ends)):                   # keep the names at the line ends apart (only names that end at the same place)
            near = [e for e in ends[:k] if abs(e[3] - ends[k][3]) < s.fs * 4]
            if near and ends[k][0] - near[-1][0] < gap:
                ends[k][0] = near[-1][0] + gap
        xmax = max(e[3] for e in ends) if ends else 0
        for ey, se, col, ex in ends:
            inside = ex < xmax - s.fs * 4                # a name inside the plot sits above its point, on a white halo
            halo = ' paint-order="stroke" stroke="#fff" stroke-width="7" stroke-linejoin="round"' if inside else ""
            s.text(ex + 11, min(max(ey + s.fs * (-.75 if inside else .35), s.fs), s.H - 2), names.get(se["key"], ""), "start", 600, INK, extra=halo)
    for m in d.get("marks", []):                         # a dot with a short note on one point of one series
        se = next(q for q in d["series"] if q["key"] == m["series"])
        i = _idx(xs, m["x"])
        px, py = x(i), y(se["values"][i])
        s.dot(px, py, 6.5, INK)
        up = m.get("pos", "above") == "above"
        s.text(px + (m.get("dx", 0)), py - s.fs * .8 if up else py + s.fs * 1.5, t.get("marks", {}).get(m["key"], ""), m.get("anchor", "middle"), 400, INK)
    return s.out()


def _idx(xs, v):
    for i, a in enumerate(xs):
        if a >= v:
            return i
    return len(xs) - 1


# ---------- ranked horizontal bars ----------

def hbars(d, t, lang, width_mm, row_mm=4.6):
    """d: {rows: [{key, value, highlight, note_key}], suffix, decimals, sign}; t: {aria, names: {key: text}, notes: {key: text}}.
    One row per name, the name on the left, the value at the end of its bar; bars start at a zero line."""
    rows = d["rows"]
    s = Svg(width_mm, row_mm * len(rows) + 1.2, t.get("aria", ""))
    names, notes = t.get("names", {}), t.get("notes", {})
    lab = max(s.tw(names.get(r["key"], r["key"])) for r in rows) + 14
    val = lambda v: fmt(v, d.get("decimals", 0), lang, sign=d.get("sign", False)) + d.get("suffix", "")
    room = max(s.tw(val(r["value"]), 600) for r in rows) + 14
    notew = max([s.tw(notes.get(r.get("note_key"), "")) for r in rows] + [0])
    vmax, vmin = max(max(r["value"] for r in rows), 0), min(min(r["value"] for r in rows), 0)
    x0, x1 = lab + (room if vmin < 0 else 0), W - room - (notew + 14 if notew else 0)
    x = lambda v: x0 + (v - vmin) / ((vmax - vmin) or 1) * (x1 - x0)
    rh = s.mm(row_mm)
    bh = min(rh * .5, s.mm(2.3))
    s.line(x(0), 0, x(0), s.H, MUTE, 1.6)
    for i, r in enumerate(rows):
        cy = rh * (i + .5) + 2
        s.hbar(x(0), x(r["value"]), cy, bh, ACC if r.get("highlight") else (MUTE if r.get("muted") else BLUE))
        s.text(0, cy + s.fs * .35, names.get(r["key"], r["key"]), "start", 600 if r.get("highlight") else 400, INK if r.get("highlight") else INK2)
        end = x(r["value"])
        s.text(end + 9 if r["value"] >= 0 else end - 9, cy + s.fs * .35, val(r["value"]), "start" if r["value"] >= 0 else "end", 600, INK)
        if r.get("note_key"):
            s.text(W, cy + s.fs * .35, notes.get(r["note_key"], ""), "end", 400, INK2)
    return s.out()


# ---------- where every 100 goes: a cascade from revenue down to profit ----------

def cascade(d, t, lang, width_mm, row_mm=5.4):
    """d: {steps: [{key, value, kind: total|cost|profit}]}, values in units of revenue = 100; t: {aria, names, prefix}.
    The first row is the whole (100). Each cost starts where the previous one ended; what is left at the end is the profit."""
    steps = d["steps"]
    s = Svg(width_mm, row_mm * len(steps) + 1, t.get("aria", ""))
    names = t.get("names", {})
    lab = max(s.tw(names.get(r["key"], r["key"])) for r in steps) + 16
    room = s.tw("$100.0", 600) + 12
    x = lambda v: lab + v / 100 * (W - lab - room)
    rh = s.mm(row_mm)
    bh = min(rh * .56, s.mm(2.8))
    pos = 100.0
    pre = t.get("prefix", "$")
    for i, r in enumerate(steps):
        cy = rh * (i + .5)
        if r["kind"] == "total":
            a, b, col = 0, 100, INK
        elif r["kind"] == "cost":
            a, b, col = pos - r["value"], pos, BLUE
            pos -= r["value"]
        else:
            a, b, col = 0, r["value"], ACC
        if r["kind"] == "cost":
            s.line(x(b), cy - rh * .5, x(b), cy + bh / 2, MUTE, 1.6)             # the step down from the row above
            s.rect(x(a), cy - bh / 2, x(b) - x(a), bh, col, rx=4)
        else:
            s.hbar(x(a), x(b), cy, bh, col)
        strong = r["kind"] != "cost"
        s.text(0, cy + s.fs * .35, names.get(r["key"], r["key"]), "start", 600 if strong else 400, INK if strong else INK2)
        s.text(x(b) + 9, cy + s.fs * .35, pre + fmt(r["value"], d.get("decimals", 0), lang), "start", 600, INK)
    return s.out()


# ---------- labelled points ----------

def scatter(d, t, lang, width_mm, height_mm):
    """d: {points: [{key, x, y, highlight, dx, dy, anchor}], x_suffix, y_suffix, x_decimals, y_decimals, x_min, x_max, y_min, y_max}
    t: {aria, names, x_label, y_label}. Every point carries its name; the axis titles sit at the ends of the axes."""
    s = Svg(width_mm, height_mm, t.get("aria", ""))
    pts, names = d["points"], t.get("names", {})
    xs_, ys_ = [p["x"] for p in pts], [p["y"] for p in pts]
    xt, xstep = nice_ticks(d.get("x_min", min(xs_)), d.get("x_max", max(xs_)), 5)
    yt, ystep = nice_ticks(d.get("y_min", min(ys_)), d.get("y_max", max(ys_)), 4)
    xlo, xhi, ylo, yhi = min(xt[0], min(xs_)), max(xt[-1], max(xs_)), min(yt[0], min(ys_)), max(yt[-1], max(ys_))
    ysuf, xsuf = d.get("y_suffix", ""), d.get("x_suffix", "")
    left = s.tw(fmt(yt[-1], _dec(ystep), lang) + ysuf) + 14
    right, top, bottom = 14, s.fs * 1.9, s.H - s.fs * 3.1
    x = lambda v: left + (v - xlo) / (xhi - xlo) * (W - left - right)
    y = lambda v: bottom - (v - ylo) / (yhi - ylo) * (bottom - top)
    for tk in yt:
        s.line(left, y(tk), W - right, y(tk))
        if not (abs(tk - ylo) < 1e-9 and abs(xt[0] - xlo) < 1e-9):
            s.text(left - 8, y(tk) + s.fs * .35, fmt(tk, _dec(ystep), lang) + ysuf, "end")
    for tk in xt:
        s.text(x(tk), bottom + s.fs * 1.25, fmt(tk, _dec(xstep), lang) + xsuf, "middle")
    if xlo < 0 < xhi:
        s.line(x(0), top, x(0), bottom, MUTE, 1.6)
    s.text(left, s.fs * .9, t.get("y_label", ""), "start", 600, INK)
    s.text(W - right, s.H - s.fs * .3, t.get("x_label", ""), "end", 600, INK)
    marks = [(x(p["x"]), y(p["y"])) for p in pts]
    boxes = []
    hit = lambda a, b: not (a[2] < b[0] or a[0] > b[2] or a[3] < b[1] or a[1] > b[3])
    for p in sorted(pts, key=lambda p: bool(p.get("highlight"))):
        px, py = x(p["x"]), y(p["y"])
        s.dot(px, py, 8, ACC if p.get("highlight") else BLUE)
    for p in sorted(pts, key=lambda p: (not p.get("highlight"), -p["x"])):
        px, py = x(p["x"]), y(p["y"])
        name = names.get(p["key"], p["key"])
        w, h = s.tw(name, 600 if p.get("highlight") else 400), s.fs
        best = None
        for anchor, dx, dy in (("start", 13, h * .35), ("end", -13, h * .35), ("middle", 0, -13), ("middle", 0, h + 11),
                               ("start", 11, -9), ("start", 11, h + 5), ("end", -11, -9), ("end", -11, h + 5),
                               ("middle", 0, h + 24), ("middle", 0, -26), ("start", 14, h + 16), ("end", -14, h + 16), ("end", -14, -20), ("start", 14, -20)):
            x0 = px + dx - (w if anchor == "end" else (w / 2 if anchor == "middle" else 0))
            box = (x0 - 2, py + dy - h, x0 + w + 2, py + dy + 3)
            if box[0] < left or box[2] > W - 2 or box[1] < top - h or box[3] > bottom + 2:
                continue
            if any(hit(box, b) for b in boxes) or any(hit(box, (mx - 9, my - 9, mx + 9, my + 9)) for mx, my in marks if (mx, my) != (px, py)):
                continue
            best = (anchor, dx, dy, box)
            break
        if not best:                                     # a crowded spot: the name moves away and a thin leader ties it to its point
            for anchor, dx, dy in (("end", -34, h + 26), ("start", 34, h + 26), ("end", -34, -30), ("start", 34, -30),
                                   ("middle", 0, h + 44), ("middle", 0, -46), ("end", -52, h + 40), ("start", 52, h + 40)):
                x0 = px + dx - (w if anchor == "end" else (w / 2 if anchor == "middle" else 0))
                box = (x0 - 2, py + dy - h, x0 + w + 2, py + dy + 3)
                if box[0] < left or box[2] > W - 2 or box[1] < top - h or box[3] > bottom + 2:
                    continue
                if any(hit(box, b) for b in boxes) or any(hit(box, (mx - 9, my - 9, mx + 9, my + 9)) for mx, my in marks if (mx, my) != (px, py)):
                    continue
                best = (anchor, dx, dy, box)
                lx = px + dx + (4 if anchor == "end" else -4 if anchor == "start" else 0)
                ly = py + dy - h * .35 if anchor != "middle" else (py + dy - h if dy > 0 else py + dy + 4)
                dd = math.hypot(lx - px, ly - py) or 1
                s.line(px + (lx - px) / dd * 11, py + (ly - py) / dd * 11, lx, ly, MUTE, 1.4)
                break
        if not best:
            best = ("start", 13, h * .35, (px + 11, py - h, px + 15 + w, py + 3))
        boxes.append(best[3])
        s.text(px + best[1], py + best[2], name, best[0], 600 if p.get("highlight") else 400, INK)
    return s.out()


# ---------- one whole split into parts ----------

def segbar(d, t, lang, width_mm):
    """d: {parts: [{key, value}], suffix}; t: {aria, names}. A tall segmented bar; each part prints its share when it fits,
    and the names stand under the bar in the order of the parts."""
    parts, names = d["parts"], t.get("names", {})
    tones = [BLUE, "#4A8FDB", "#8DB6EA", "#C4D8F3", "#DCE3EC", "#EDF0F4"]      # one hue, dark to light; the last parts are context
    s = Svg(width_mm, 5.6 + SMALL_PT / 72 * 25.4 * 2.9, t.get("aria", ""))
    total = sum(p["value"] for p in parts)
    bh, gap, x0 = s.mm(5.2), 3, 0
    for i, p in enumerate(parts):
        w = p["value"] / total * (W - gap * (len(parts) - 1))
        col = ACC if p.get("highlight") else tones[min(i, len(tones) - 1)]
        s.rect(x0, 0, w, bh, col, rx=5)
        lab = fmt(p["value"], d.get("decimals", 0), lang) + d.get("suffix", "%")
        dark = i >= 2 and not p.get("highlight")
        if s.tw(lab, 600) + 12 < w:
            s.text(x0 + 8, bh / 2 + s.fs * .35, lab, "start", 600, INK if dark else "#fff")
        name = names.get(p["key"], p["key"])
        if s.tw(name) < w + 2:
            s.text(x0 + 1, bh + s.fs * 1.35, name, "start", 400, INK2)
        else:                                            # a narrow part: its name on a second line, under its own start
            s.text(min(x0 + 1, W - s.tw(name)), bh + s.fs * 2.55, name, "start", 400, INK2)
        x0 += w + gap
    return s.out()


# ---------- the cycle matrix: level against direction, with the path of the last months ----------

def quadrant(d, t, lang, width_mm, height_mm):
    """d: {trail: [{x, y, label}], x_lim, y_lim}: x = level against trend (above zero: above trend), y = direction (above zero:
    rising). The four fields are the phases of the EconoBeats cycle indicators (same rule, same colours):
    Expansion (above trend, rising), Slowdown (above, falling), Contraction (below, falling), Recovery (below, rising).
    t: {aria, phases: {name: text}, x_label, y_label, now}."""
    s = Svg(width_mm, height_mm, t.get("aria", ""))
    tr = d["trail"]
    left, right, top, bottom = s.fs * 1.5, 4, 4, s.H - s.fs * 1.6
    xl = d.get("x_lim") or max(abs(p["x"]) for p in tr) * 1.7
    yl = d.get("y_lim") or max(abs(p["y"]) for p in tr) * 1.7
    x = lambda v: left + (max(-xl, min(xl, v)) + xl) / (2 * xl) * (W - left - right)
    y = lambda v: bottom - (max(-yl, min(yl, v)) + yl) / (2 * yl) * (bottom - top)
    cx, cy = x(0), y(0)
    fields = {"Expansion": (cx, top, W - right - cx, cy - top), "Slowdown": (cx, cy, W - right - cx, bottom - cy),
              "Contraction": (left, cy, cx - left, bottom - cy), "Recovery": (left, top, cx - left, cy - top)}
    ph = t.get("phases", {})
    for name, (fx, fy, fw, fh) in fields.items():
        s.rect(fx + 2, fy + 2, fw - 4, fh - 4, PHASES[name], rx=10, opacity=.16)
        tx = fx + 12 if name in ("Recovery", "Contraction") else fx + fw - 12
        ty = fy + s.fs * 1.35 if name in ("Recovery", "Expansion") else fy + fh - s.fs * .7
        s.text(tx, ty, ph.get(name, name), "start" if name in ("Recovery", "Contraction") else "end", 600, INK)
    pts = [(x(p["x"]), y(p["y"])) for p in tr]
    s.path("M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts), INK, w=3, opacity=.7)
    for (px, py), p in zip(pts[:-1], tr[:-1]):
        s.dot(px, py, 5.5, INK)
        if p.get("label"):
            s.text(px + p.get("dx", 12), py + p.get("dy", -10), t.get("first", p["label"]), p.get("anchor", "start"), 400, INK2, extra=HALO)
    px, py = pts[-1]
    s.dot(px, py, 10, ACC)
    last = tr[-1]
    right_side = px < left + (W - left - right) * .6
    s.text(px + (15 if right_side else -15), py + s.fs * .35, t.get("now", last.get("label", "")), "start" if right_side else "end", 600, INK)
    s.text(left + (W - left - right) / 2, s.H - s.fs * .25, t.get("x_label", ""), "middle")
    s.text(s.fs * .9, top + (bottom - top) / 2, t.get("y_label", ""), "middle", extra=f' transform="rotate(-90 {s.fs * .9:.1f} {top + (bottom - top) / 2:.1f})"')
    return s.out()


# ---------- the level against its trend over time, the gap between the two filled ----------

def gapline(d, t, lang, width_mm, height_mm):
    """d: {x: [months], values, base (the trend the level is read against), divide, decimals}.
    The series in blue, its trend dashed; the gap is filled blue where the series is above the trend and orange where below.
    t: {aria, base, now}."""
    s = Svg(width_mm, height_mm, t.get("aria", ""))
    k = d.get("divide", 1) or 1
    xs = d["x"]
    vals, base = [v / k for v in d["values"]], [v / k for v in d["base"]]
    n = len(xs)
    ticks, step = nice_ticks(min(vals + base), max(vals + base), 3)
    lo, hi = min(min(vals), ticks[0]), max(max(vals), ticks[-1])
    dec = d.get("decimals", _dec(step))
    left = max(s.tw(fmt(tk, dec, lang)) for tk in ticks) + 14
    right, top, bottom = 14, s.fs * 1.5, s.H - s.fs * 1.9
    x = lambda i: left + i / (n - 1) * (W - left - right)
    y = lambda v: bottom - (v - lo) / (hi - lo) * (bottom - top)
    for tk in ticks:
        s.line(left, y(tk), W - right, y(tk))
        s.text(left - 8, y(tk) + s.fs * .35, fmt(tk, dec, lang), "end")
    a0 = 0
    for i in range(1, n):                                # one filled shape per stretch above or below the trend
        side = vals[i] >= base[i]
        if i == n - 1 or (vals[i + 1] >= base[i + 1]) != side:
            end = min(i + 1, n - 1)
            up = " L".join(f"{x(j):.1f},{y(vals[j]):.1f}" for j in range(a0, end + 1))
            dn = " L".join(f"{x(j):.1f},{y(base[j]):.1f}" for j in range(end, a0 - 1, -1))
            s.path(f"M{up} L{dn} z", fill=BLUE if side else ACC, opacity=.16 if side else .2)
            a0 = end
    s.path("M" + " L".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(base)), INK2, w=2, dash="9 6")
    s.path("M" + " L".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(vals)), BLUE, w=3.2)
    years = sorted({v[:4] for v in xs})
    need = max(1, math.ceil(len(years) * s.tw("2000") * 1.5 / (W - left - right)))
    every = next((q for q in (1, 2, 4, 5, 10, 20, 25, 50) if q >= need), 50)
    for yr in years:
        if int(yr) % every == 0:
            i = next(j for j, v in enumerate(xs) if v[:4] == yr)
            if x(i) + s.tw(yr) < W - right + 2:
                s.text(x(i), s.H - s.fs * .35, yr, "start")
    head = range(0, max(2, n // 4))                      # the trend is named where the line leaves room: on the side the line is not
    above = sum(vals[i] > base[i] for i in head) > len(head) / 2
    if t.get("base"):
        s.text(left + 6, y(base[0]) + (s.fs * 1.15 if above else -s.fs * .45), t["base"], "start", 400, INK2, extra=HALO)
    s.dot(x(n - 1), y(vals[-1]), 8, ACC)
    if t.get("now"):
        s.text(x(n - 1) - 12, y(vals[-1]) + (s.fs * 1.3 if vals[-1] < base[-1] else -s.fs * .7), t["now"], "end", 600, INK, extra=HALO)
    return s.out()


# ---------- a stylised cycle: four phases in their order, with the industry and the economy placed on it ----------

def wave(d, t, lang, width_mm, height_mm):
    """d: {pins: [{key, angle, phase, accent}]}: angle in degrees along one cycle, 0 = trough, 90 = crossing the trend upwards,
    180 = peak, 270 = crossing downwards (calc.py computes it from level and direction, each scaled by its own history).
    t: {aria, phases: {name: text}, pins: {key: text}, base}. A drawing of where things stand, not a measured curve."""
    s = Svg(width_mm, height_mm, t.get("aria", ""))
    left, right, top, bottom = 6, 6, s.fs * 2.2, s.H - s.fs * 1.9
    amp, mid = (bottom - top) / 2 - s.fs * .3, (top + bottom) / 2
    x = lambda a: left + a / 360 * (W - left - right)
    y = lambda a: mid + amp * math.cos(math.radians(a))
    order = ["Recovery", "Expansion", "Slowdown", "Contraction"]
    names = t.get("phases", {})
    on = {p["phase"] for p in d["pins"] if p.get("accent")}
    for q, name in enumerate(order):
        a0, a1 = q * 90, (q + 1) * 90
        s.rect(x(a0) + 2, top - s.fs * .6, x(a1) - x(a0) - 4, bottom - top + s.fs * 1.2, PHASES[name], rx=10, opacity=.13)
        s.text((x(a0) + x(a1)) / 2, s.H - s.fs * .35, names.get(name, name), "middle", 600 if name in on else 400, INK if name in on else INK2)
    s.line(left, mid, W - right, mid, INK2, 2, "9 6")
    s.text(left + 10, mid - s.fs * .45, t.get("base", ""), "start", 400, INK2)
    for q, name in enumerate(order):
        pts = [(x(a), y(a)) for a in range(q * 90, (q + 1) * 90 + 1, 3)]
        s.path("M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts), PHASES[name], w=5)
    for p in sorted(d["pins"], key=lambda p: bool(p.get("accent"))):
        a = p["angle"] % 360
        px, py = x(a), y(a)
        s.dot(px, py, 10, ACC if p.get("accent") else INK)
        word = t.get("pins", {}).get(p["key"], p["key"])
        if 150 <= a <= 210 or a < 30 or a > 330:         # at the peak or in the trough: the name sits above the point
            anchor = "start" if a < 30 else "end" if a > 330 else "middle"
            tx, ty = px + (-10 if a > 330 else 10 if a < 30 else 0), py - s.fs * .95
        elif a < 180:                                    # on the way up: under the curve, to the right
            anchor, tx, ty = "start", px + 16, py + s.fs * 1.0
        else:                                            # on the way down: under the curve, to the left
            anchor, tx, ty = "end", px - 16, py + s.fs * 1.0
        tx = min(max(tx, left + (s.tw(word, 600) if anchor == "end" else s.tw(word, 600) / 2 if anchor == "middle" else 0)),
                 W - right - (s.tw(word, 600) if anchor == "start" else s.tw(word, 600) / 2 if anchor == "middle" else 0))
        s.text(tx, ty, word, anchor, 600, INK, extra=HALO)
    return s.out()


# ---------- ranges: a low, a middle and a high per row (scenarios, valuation ranges) ----------

def ranges(d, t, lang, width_mm, row_mm=5.2):
    """d: {rows: [{key, low, high, mark, highlight}], suffix, decimals}; t: {aria, names, mark}.
    A thin bar from low to high with a dot at `mark` (for example today's value against its own history)."""
    rows, names = d["rows"], t.get("names", {})
    s = Svg(width_mm, row_mm * len(rows) + SMALL_PT / 72 * 25.4 * 1.6, t.get("aria", ""))
    lab = max(s.tw(names.get(r["key"], r["key"])) for r in rows) + 16
    lo, hi = min(r["low"] for r in rows), max(r["high"] for r in rows)
    ticks, step = nice_ticks(lo, hi, 4)
    lo, hi = min(lo, ticks[0]), max(hi, ticks[-1])
    x = lambda v: lab + (v - lo) / (hi - lo) * (W - lab - 20)
    rh = s.mm(row_mm)
    for tk in ticks:
        s.line(x(tk), 0, x(tk), rh * len(rows))
        s.text(x(tk), rh * len(rows) + s.fs * 1.2, fmt(tk, _dec(step), lang) + d.get("suffix", ""), "middle")
    for i, r in enumerate(rows):
        cy = rh * (i + .5)
        s.rect(x(r["low"]), cy - s.mm(.75), x(r["high"]) - x(r["low"]), s.mm(1.5), BLUE_SOFT, rx=s.mm(.75))
        s.dot(x(r["mark"]), cy, 8, ACC if r.get("highlight") else BLUE)
        s.text(0, cy + s.fs * .35, names.get(r["key"], r["key"]), "start", 400, INK2)
    return s.out()


KINDS = {"columns": columns, "lines": lines, "scatter": scatter, "quadrant": quadrant, "gapline": gapline, "wave": wave}
ROW_KINDS = {"hbars": hbars, "cascade": cascade, "segbar": segbar, "ranges": ranges}


def draw(dataset, texts, lang, width_mm, height_mm=None):
    """Draw one chart dataset (data/charts/<name>.json) with the words of one language."""
    kind = dataset["kind"]
    if kind in KINDS:
        return KINDS[kind](dataset, texts, lang, width_mm, height_mm or dataset.get("height_mm", 50))
    if kind == "segbar":
        return segbar(dataset, texts, lang, width_mm)
    return ROW_KINDS[kind](dataset, texts, lang, width_mm, dataset.get("row_mm", 4.8))
