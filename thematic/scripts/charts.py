"""Charts for the thematic reports: plain SVG drawn from numbers, in the report's four colours.

One unit of the drawing is a tenth of a millimetre on the printed page, so text has the same printed size in every
chart: labels and axis text at the page's small print (7 pt), the figures a chart is about at the text size (9.6 pt).

What a colour means, in every chart of a report (thematic/SPEC.md):
  blue    the theme itself (here: copper)
  orange  now, or the one thing the chart is about
  black   the market or the benchmark it is compared with
  grey    context: the past, the other countries, the average
"""
from decimal import ROUND_HALF_UP, Decimal

BLUE, ORANGE, BLACK, GREY, RULE = "#1060D0", "#FF6A00", "#16181C", "#A9AEB6", "#C9CDD3"
INK, INK2 = "#16181C", "#5A6069"
DARK = {"ink": "#FFFFFF", "ink2": "#B4B8BF", "rule": "#4A4F57", "blue": "#4A8FDB", "black": "#FFFFFF", "grey": "#7B818B"}
LIGHT = {"ink": INK, "ink2": INK2, "rule": RULE, "blue": BLUE, "black": BLACK, "grey": GREY}
PT = 25.4 / 72 * 10            # one typographic point, in drawing units
XS, SM = 7 * PT, 9.6 * PT      # the two text sizes a chart uses
MINUS = "−"


def fmt(x, decimals=0, lang="en", sign=False):
    """7,066.2 in English, 7.066,2 in Romanian; rounds half up on the decimal text of the number."""
    q = Decimal(repr(abs(float(x)))).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    s = f"{q:,.{decimals}f}"
    if lang == "ro":
        s = s.replace(",", " ").replace(".", ",").replace(" ", ".")
    if x < 0 and q != 0:
        return MINUS + s
    return ("+" + s) if sign and q != 0 else s


def _open(w_mm, h_mm, label):
    W, H = round(w_mm * 10), round(h_mm * 10)
    return W, H, [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{label}" font-family="Geist, Arial, sans-serif">']


def _text(x, y, s, size=XS, fill=INK2, anchor="start", weight=400, halo=None):
    """`halo`: the colour of the surface, drawn as an outline behind the letters so a label stays readable over a line."""
    h = f' stroke="{halo}" stroke-width="14" stroke-linejoin="round" paint-order="stroke"' if halo else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:.1f}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{h}>{s}</text>'


def _path(pts):
    return "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)


def lines(series, w_mm, h_mm, label, xticks=(), hlines=(), marks=(), band=None, ymin=None, ymax=None, right_mm=13, top_mm=5, theme=LIGHT, left_mm=0.5):
    """Lines over a common x axis.

    series  [{"pts": [(x, y)], "color", "width" (mm), "dash", "end": text written at the right end, "end_color"}]
    xticks  [(x, text)] along the bottom
    hlines  [(y, text, color)] a dashed level with its name at the left
    marks   [(x, y, text, color, "above" | "below" | "right" | "left")] a dot with its name
    band    (y0, y1, color) a pale horizontal band behind the lines
    """
    W, H, o = _open(w_mm, h_mm, label)
    left, right, top, bottom = left_mm * 10, W - right_mm * 10, top_mm * 10, H - (XS + 14)
    xs = [p[0] for s in series for p in s["pts"]]
    ys = [p[1] for s in series for p in s["pts"]] + [h[0] for h in hlines]
    x0, x1 = min(xs), max(xs)
    y0 = min(ys) if ymin is None else ymin
    y1 = max(ys) if ymax is None else ymax
    X = lambda v: left + (v - x0) / (x1 - x0) * (right - left)
    Y = lambda v: bottom - 6 - (v - y0) / (y1 - y0) * (bottom - 6 - top)
    if band:
        o.append(f'<rect x="{left:.1f}" y="{Y(band[1]):.1f}" width="{right - left:.1f}" height="{Y(band[0]) - Y(band[1]):.1f}" fill="{band[2]}" opacity=".14"/>')
    o.append(f'<line x1="{left:.1f}" y1="{bottom:.1f}" x2="{right:.1f}" y2="{bottom:.1f}" stroke="{theme["rule"]}" stroke-width="2"/>')
    for xv, t in xticks:
        o.append(_text(X(xv), H - 4, t, fill=theme["ink2"], anchor="middle" if left + 30 < X(xv) < right - 30 else ("start" if X(xv) <= left + 30 else "end")))
    surface = "#0C0C0E" if theme is DARK else "#fff"
    for yv, t, col in hlines:
        o.append(f'<line x1="{left:.1f}" y1="{Y(yv):.1f}" x2="{right:.1f}" y2="{Y(yv):.1f}" stroke="{col}" stroke-width="2" stroke-dasharray="8 8"/>')
    if ymin is not None or ymax is not None:                 # a line that leaves the frame is cut at the frame
        o.append(f'<clipPath id="f{id(series)}"><rect x="{left:.1f}" y="{top - 6:.1f}" width="{right - left + 6:.1f}" height="{bottom - top + 6:.1f}"/></clipPath><g clip-path="url(#f{id(series)})">')
    for s in series:
        dash = f' stroke-dasharray="{s["dash"]}"' if s.get("dash") else ""
        o.append(f'<path d="{_path([(X(a), Y(b)) for a, b in s["pts"]])}" fill="none" stroke="{s["color"]}" stroke-width="{s.get("width", .45) * 10:.1f}" '
                 f'stroke-linejoin="round" stroke-linecap="round"{dash} opacity="{s.get("opacity", 1)}"/>')
    if ymin is not None or ymax is not None:
        o.append("</g>")
    for yv, t, col in hlines:
        if t:
            o.append(_text(left + 4, Y(yv) - 9, t, fill=theme["ink2"], halo=surface))
    for s in series:
        if s.get("end"):
            ex, ey = X(s["pts"][-1][0]), Y(s["pts"][-1][1]) + s.get("end_dy", 0) * 10
            o.append(_text(ex + 12, ey + SM * .35, s["end"], size=SM, fill=s.get("end_color", theme["ink"]), weight=600))
    for xv, yv, t, col, where in marks:
        cx, cy = X(xv), Y(yv)
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="{col}" stroke="{surface}" stroke-width="4"/>')
        if where == "above":
            o.append(_text(cx, cy - 18, t, size=SM, fill=theme["ink"], anchor="middle", halo=surface))
        elif where == "below":
            o.append(_text(cx, cy + SM + 12, t, size=SM, fill=theme["ink"], anchor="middle", halo=surface))
        elif where == "left":
            o.append(_text(cx - 16, cy + SM * .35, t, size=SM, fill=theme["ink"], anchor="end", halo=surface))
        else:
            o.append(_text(cx + 16, cy + SM * .35, t, size=SM, fill=theme["ink"], halo=surface))
    o.append("</svg>")
    return "\n".join(o)


def hbars(rows, w_mm, label, row_mm=6.2, label_mm=34, value_mm=16, vmax=None, theme=LIGHT):
    """Horizontal bars, one per row: the name on the left, the bar, the figure at its end.
    rows  [(name, value, color, text of the figure)]"""
    h_mm = row_mm * len(rows)
    W, H, o = _open(w_mm, h_mm, label)
    x0, x1 = label_mm * 10, W - value_mm * 10
    top = max(v for _, v, _, _ in rows) if vmax is None else vmax
    for i, (name, v, col, t) in enumerate(rows):
        cy = (i + .5) * row_mm * 10
        bw = max(v / top * (x1 - x0), 4)
        o.append(_text(0, cy + SM * .35, name, size=SM, fill=theme["ink"]))
        o.append(f'<rect x="{x0:.1f}" y="{cy - 14:.1f}" width="{bw:.1f}" height="28" rx="6" fill="{col}"/>')
        o.append(_text(x0 + bw + 12, cy + SM * .35, t, size=SM, fill=theme["ink"], weight=600))
    o.append("</svg>")
    return "\n".join(o)


def vbars(vals, labels, w_mm, h_mm, label, colors, texts=None, mean=None, top_mm=6, theme=LIGHT, tick_every=1):
    """Vertical bars from a zero line. `texts` are the figures written above the bars (None: nothing above that bar).
    mean  (value, text) a dashed level with its name at the left"""
    W, H, o = _open(w_mm, h_mm, label)
    n = len(vals)
    bottom, top = H - (XS + 14), top_mm * 10
    hi, lo = max(max(vals), mean[0] if mean else 0), min(min(vals), 0)
    Y = lambda v: bottom - (v - lo) / (hi - lo) * (bottom - top)
    pad = 30                                              # room at both ends for a figure wider than its bar
    step = (W - 2 * pad) / n
    bw = min(step * .7, 90)
    for i, v in enumerate(vals):
        cx = pad + (i + .5) * step
        y_a, y_b = sorted((Y(v), Y(0)))
        o.append(f'<rect x="{cx - bw / 2:.1f}" y="{y_a:.1f}" width="{bw:.1f}" height="{max(y_b - y_a, 2):.1f}" rx="{min(6, bw / 3):.1f}" fill="{colors[i]}"/>')
        if texts and texts[i]:
            o.append(_text(cx, y_a - 10, texts[i], size=SM, fill=theme["ink"], anchor="middle", weight=600))
        if labels[i] and i % tick_every == 0:
            o.append(_text(cx, H - 4, labels[i], fill=theme["ink2"], anchor="middle"))
    o.append(f'<line x1="0" y1="{Y(0):.1f}" x2="{W}" y2="{Y(0):.1f}" stroke="{theme["rule"]}" stroke-width="2"/>')
    if mean:
        o.append(f'<line x1="0" y1="{Y(mean[0]):.1f}" x2="{W}" y2="{Y(mean[0]):.1f}" stroke="{theme["ink2"]}" stroke-width="2" stroke-dasharray="8 8"/>')
        o.append(_text(4, Y(mean[0]) - 9, mean[1], fill=theme["ink2"], halo="#0C0C0E" if theme is DARK else "#fff"))
    o.append("</svg>")
    return "\n".join(o)


def span(w_mm, label, parts, total_text, h_mm=13, theme=LIGHT):
    """A length of time as one bar cut into stages. parts  [(share, name, color)]"""
    W, H, o = _open(w_mm, h_mm, label)
    x, total = 0, sum(p[0] for p in parts)
    usable = W - 4 * (len(parts) - 1)
    for share, name, col in parts:
        w = share / total * usable
        o.append(f'<rect x="{x:.1f}" y="0" width="{w:.1f}" height="34" rx="8" fill="{col}"/>')
        o.append(_text(x + 2, 34 + XS + 12, name, fill=theme["ink2"]))
        x += w + 4
    o.append(_text(W, 34 + XS + 12, total_text, fill=theme["ink"], anchor="end", weight=600))
    o.append("</svg>")
    return "\n".join(o)
