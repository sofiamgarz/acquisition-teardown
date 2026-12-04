"""A small SVG charting library (no dependencies).

Every chart is a pure function from data to an SVG string, so it can be tested,
embedded in HTML or written to a file for the README. Axes use "nice" tick values
(Heckbert, Graphics Gems, 1990): round step sizes of 1, 2, 5 or 10 times a power of ten.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from html import escape

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
INK, MUTED, GRID = "#1d1d1f", "#6b6b70", "#e6e6e3"
BLUE, ORANGE, GREEN, RED, PURPLE, TEAL, GOLD, GREY = (
    "#3b5bdb",
    "#e8590c",
    "#2f9e44",
    "#c92a2a",
    "#7048e8",
    "#0c8599",
    "#f08c00",
    "#adb5bd",
)
DEAL_COLORS = {"Brightcove": PURPLE, "Vimeo": TEAL, "Eventbrite": ORANGE}

Fmt = Callable[[float], str]


# ---------- maths helpers ----------


def nice_number(x: float, *, round_: bool) -> float:
    """Closest (round_) or next larger "nice" number: 1, 2, 5 or 10 times a power of ten."""
    if x <= 0:
        return 1.0
    exp = math.floor(math.log10(x))
    f = x / 10**exp
    if round_:
        nf = 1 if f < 1.5 else 2 if f < 3 else 5 if f < 7 else 10
    else:
        nf = 1 if f <= 1 else 2 if f <= 2 else 5 if f <= 5 else 10
    return nf * 10**exp


def nice_ticks(lo: float, hi: float, count: int = 5) -> list[float]:
    """Round tick values that cover [lo, hi] with about `count` intervals."""
    if hi < lo:
        lo, hi = hi, lo
    if hi == lo:
        hi = lo + 1
    span = nice_number(hi - lo, round_=False)
    step = nice_number(span / count, round_=True)
    start = math.floor(lo / step) * step
    stop = math.ceil(hi / step) * step
    n = round((stop - start) / step)
    return [round(start + i * step, 12) for i in range(n + 1)]


class Scale:
    """Linear map from a data interval onto a pixel interval."""

    def __init__(self, d0: float, d1: float, r0: float, r1: float):
        self.d0, self.d1, self.r0, self.r1 = d0, d1, r0, r1

    def __call__(self, v: float) -> float:
        if self.d1 == self.d0:
            return (self.r0 + self.r1) / 2
        return self.r0 + (v - self.d0) / (self.d1 - self.d0) * (self.r1 - self.r0)


def lerp_color(c0: str, c1: str, t: float) -> str:
    t = min(max(t, 0.0), 1.0)
    a = [int(c0[i : i + 2], 16) for i in (1, 3, 5)]
    b = [int(c1[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b, strict=True))


def diverging(t: float) -> str:
    """Green (good, t=0) through yellow to red (bad, t=1)."""
    return (
        lerp_color("#2f9e44", "#ffd43b", t * 2)
        if t < 0.5
        else lerp_color("#ffd43b", "#c92a2a", (t - 0.5) * 2)
    )


# ---------- SVG document ----------


class Svg:
    def __init__(self, width: int, height: int, title: str = "", subtitle: str = ""):
        self.width, self.height = width, height
        self.parts: list[str] = []
        self.top = 16
        if title:
            self.text(16, 26, title, size=16, weight=600)
            self.top = 40
        if subtitle:
            self.text(16, self.top + 6, subtitle, size=12, color=MUTED)
            self.top += 22

    def add(self, s: str) -> None:
        self.parts.append(s)

    def text(
        self,
        x: float,
        y: float,
        s: str,
        *,
        size: int = 11,
        color: str = INK,
        anchor: str = "start",
        weight: int = 400,
        rotate: float | None = None,
    ) -> None:
        rot = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate else ""
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" font-weight="{weight}"{rot}>{escape(s)}</text>'
        )

    def rect(self, x, y, w, h, fill, *, tip: str = "", opacity: float = 1.0, stroke=""):
        if w < 0:
            x, w = x + w, -w
        if h < 0:
            y, h = y + h, -h
        st = f' stroke="{stroke}"' if stroke else ""
        op = f' fill-opacity="{opacity}"' if opacity < 1 else ""
        title = f"<title>{escape(tip)}</title>" if tip else ""
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"'
            f"{op}{st}>{title}</rect>"
        )

    def line(self, x1, y1, x2, y2, *, color=GRID, width=1.0, dash: str = "") -> None:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{width}"{d}/>'
        )

    def circle(self, x, y, r, fill, *, tip: str = "", opacity=0.85, stroke="#ffffff") -> None:
        title = f"<title>{escape(tip)}</title>" if tip else ""
        self.add(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" '
            f'fill-opacity="{opacity}" stroke="{stroke}">{title}</circle>'
        )

    def polyline(self, points: Sequence[tuple[float, float]], color: str, width=2.0) -> None:
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        self.add(
            f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}" '
            'stroke-linejoin="round"/>'
        )

    def legend(self, x: float, y: float, items: Sequence[tuple[str, str]]) -> None:
        for name, color in items:
            self.rect(x, y - 9, 10, 10, color)
            self.text(x + 14, y, name)
            x += 14 + 6.5 * len(name) + 18

    def render(self) -> str:
        body = "".join(self.parts)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'width="{self.width}" height="{self.height}" font-family="{FONT}" role="img">'
            f'<rect width="100%" height="100%" fill="#ffffff" rx="8"/>{body}</svg>'
        )


def _y_axis(svg: Svg, scale: Scale, ticks, x0: float, x1: float, fmt: Fmt) -> None:
    for t in ticks:
        y = scale(t)
        svg.line(x0, y, x1, y, color=GRID if t else "#9a9a9a")
        svg.text(x0 - 6, y + 4, fmt(t), anchor="end", color=MUTED, size=10)


def _x_axis(svg: Svg, scale: Scale, ticks, y0: float, y1: float, fmt: Fmt) -> None:
    for t in ticks:
        x = scale(t)
        svg.line(x, y0, x, y1, color=GRID if t else "#9a9a9a")
        svg.text(x, y1 + 14, fmt(t), anchor="middle", color=MUTED, size=10)


# ---------- charts ----------


def grouped_bars(
    title: str,
    categories: Sequence[str],
    series: Sequence[tuple[str, Sequence[float | None], str]],
    fmt: Fmt,
    *,
    subtitle: str = "",
    value_labels: bool = False,
    width: int = 720,
    height: int = 320,
) -> str:
    svg = Svg(width, height, title, subtitle)
    left, right, bottom = 64, 16, 46
    top = svg.top + 14
    values = [v for _, vs, _ in series for v in vs if v is not None]
    ticks = nice_ticks(min([*values, 0.0]), max([*values, 0.0]))
    y = Scale(ticks[0], ticks[-1], height - bottom, top)
    _y_axis(svg, y, ticks, left, width - right, fmt)
    group = (width - left - right) / len(categories)
    bar = group * 0.72 / len(series)
    for i, cat in enumerate(categories):
        gx = left + i * group + group * 0.14
        for j, (name, vals, color) in enumerate(series):
            v = vals[i]
            if v is None:
                continue
            x = gx + j * bar
            svg.rect(x, y(0), bar - 2, y(v) - y(0), color, tip=f"{name} {cat}: {fmt(v)}")
            if value_labels:
                ly = y(v) - 4 if v >= 0 else y(v) + 12
                svg.text(x + (bar - 2) / 2, ly, fmt(v), anchor="middle", size=9, color=MUTED)
        svg.text(left + (i + 0.5) * group, height - bottom + 16, cat, anchor="middle")
    svg.legend(left, height - 10, [(n, c) for n, _, c in series])
    return svg.render()


def stacked_cost_bars(
    title: str,
    rows: Sequence[tuple[str, Sequence[tuple[str, float, str]], float]],
    *,
    subtitle: str = "",
    width: int = 760,
) -> str:
    """Horizontal bars: each cost as % of revenue, stacked. A dashed line marks 100% (revenue);
    the label shows the operating margin = 100% - total costs."""
    row_h, gap = 34, 18
    height = 110 + len(rows) * (row_h + gap)
    svg = Svg(width, height, title, subtitle)
    left, right = 110, 110
    top = svg.top + 16
    total_max = max(sum(v for _, v, _ in parts) for _, parts, _ in rows)
    ticks = nice_ticks(0, max(total_max, 1.0), 6)
    x = Scale(0, ticks[-1], left, width - right)
    bottom = top + len(rows) * (row_h + gap)
    _x_axis(svg, x, ticks, top - 6, bottom - gap + 6, lambda v: f"{v * 100:.0f}%")
    for i, (label, parts, margin) in enumerate(rows):
        yy = top + i * (row_h + gap)
        svg.text(left - 8, yy + row_h / 2 + 4, label, anchor="end", weight=600)
        cursor = 0.0
        for name, v, color in parts:
            svg.rect(
                x(cursor),
                yy,
                x(cursor + v) - x(cursor),
                row_h,
                color,
                tip=f"{label} {name}: {v * 100:.1f}% of revenue",
            )
            if v > 0.07:
                svg.text(
                    x(cursor + v / 2),
                    yy + row_h / 2 + 4,
                    f"{v * 100:.0f}%",
                    anchor="middle",
                    color="#ffffff",
                    size=10,
                )
            cursor += v
        color = GREEN if margin >= 0 else RED
        svg.text(
            width - right + 10,
            yy + row_h / 2 + 4,
            f"margin {margin * 100:+.1f}%",
            color=color,
            weight=600,
        )
    svg.line(x(1.0), top - 10, x(1.0), bottom - gap + 10, color=INK, width=1.5, dash="5 4")
    svg.text(x(1.0), top - 14, "revenue = 100%", anchor="middle", color=INK, size=10)
    names = []
    for _, parts, _ in rows:
        for name, _, color in parts:
            if (name, color) not in names:
                names.append((name, color))
    svg.legend(left, height - 14, names)
    return svg.render()


def waterfall(
    title: str,
    steps: Sequence[tuple[str, float, str]],
    fmt: Fmt,
    *,
    subtitle: str = "",
    width: int = 720,
    height: int = 330,
) -> str:
    """steps: (label, value, kind) with kind "total" (bar from zero) or "delta" (floating)."""
    svg = Svg(width, height, title, subtitle)
    left, right, bottom = 72, 16, 56
    top = svg.top + 16
    levels, running = [], 0.0
    for _, v, kind in steps:
        start = 0.0 if kind == "total" else running
        end = v if kind == "total" else running + v
        levels.append((start, end))
        running = end
    flat = [v for pair in levels for v in pair]
    ticks = nice_ticks(min([*flat, 0.0]), max(flat))
    y = Scale(ticks[0], ticks[-1], height - bottom, top)
    _y_axis(svg, y, ticks, left, width - right, fmt)
    slot = (width - left - right) / len(steps)
    for i, ((label, v, kind), (start, end)) in enumerate(zip(steps, levels, strict=True)):
        x = left + i * slot + slot * 0.18
        w = slot * 0.64
        color = BLUE if kind == "total" else (GREEN if v < 0 else RED)
        svg.rect(x, y(start), w, y(end) - y(start), color, tip=f"{label}: {fmt(v)}")
        sign = "" if kind == "total" else ("+" if v > 0 else "−")
        svg.text(
            x + w / 2,
            min(y(start), y(end)) - 5,
            sign + fmt(abs(v)),
            anchor="middle",
            weight=600,
            size=10,
        )
        for k, part in enumerate(_wrap(label, 18)):
            svg.text(x + w / 2, height - bottom + 16 + 12 * k, part, anchor="middle", size=10)
        if i + 1 < len(steps):
            svg.line(x + w, y(end), x + slot, y(end), color="#9a9a9a", dash="3 3")
    return svg.render()


def _wrap(s: str, n: int) -> list[str]:
    words, lines, cur = s.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return [*lines, cur]


def heatmap(
    title: str,
    row_labels: Sequence[str],
    col_labels: Sequence[str],
    values: Sequence[Sequence[float | None]],
    fmt: Fmt,
    *,
    subtitle: str = "",
    good: float,
    bad: float,
    none_label: str = "never",
    width: int = 560,
) -> str:
    """Grid of coloured cells; `good` maps to green and `bad` (or None) to red."""
    cell_h = 40
    height = 110 + len(row_labels) * cell_h + 20
    svg = Svg(width, height, title, subtitle)
    left, top = 120, svg.top + 30
    cell_w = (width - left - 16) / len(col_labels)
    for j, c in enumerate(col_labels):
        svg.text(left + (j + 0.5) * cell_w, top - 8, c, anchor="middle", color=MUTED)
    for i, r in enumerate(row_labels):
        yy = top + i * cell_h
        svg.text(left - 8, yy + cell_h / 2 + 4, r, anchor="end", color=MUTED)
        for j, v in enumerate(values[i]):
            t = 1.0 if v is None else (v - good) / (bad - good)
            svg.rect(
                left + j * cell_w + 1,
                yy + 1,
                cell_w - 2,
                cell_h - 2,
                diverging(t),
                tip=f"{r}, {col_labels[j]}: {none_label if v is None else fmt(v)}",
            )
            label = none_label if v is None else fmt(v)
            dark = 0.25 < t < 0.8
            svg.text(
                left + (j + 0.5) * cell_w,
                yy + cell_h / 2 + 4,
                label,
                anchor="middle",
                color=INK if dark else "#ffffff",
                weight=600,
            )
    return svg.render()


def tornado(
    title: str,
    bars: Sequence[tuple[str, float | None, float | None]],
    base: float,
    fmt: Fmt,
    *,
    subtitle: str = "",
    cap: float | None = None,
    width: int = 720,
) -> str:
    """One horizontal bar per input, from its 'down' to its 'up' result around `base`."""
    row = 30
    height = 120 + len(bars) * row
    svg = Svg(width, height, title, subtitle)
    left, right = 170, 24
    top = svg.top + 16
    cap = cap or max(v for _, a, b in bars for v in (a, b) if v is not None) * 1.1
    vals = [min(v, cap) if v is not None else cap for _, a, b in bars for v in (a, b)]
    ticks = nice_ticks(min([*vals, base]), max([*vals, base]))
    x = Scale(ticks[0], ticks[-1], left, width - right)
    bottom = top + len(bars) * row
    _x_axis(svg, x, ticks, top - 4, bottom, fmt)
    for i, (label, low, high) in enumerate(bars):
        yy = top + i * row + 5
        svg.text(left - 8, yy + 14, label, anchor="end")
        for v, color, name in ((low, BLUE, "input down"), (high, ORANGE, "input up")):
            shown = cap if v is None else min(v, cap)
            svg.rect(
                x(base),
                yy,
                x(shown) - x(base),
                row - 10,
                color,
                opacity=0.85,
                tip=f"{label}, {name}: {'never' if v is None else fmt(v)}",
            )
    svg.line(x(base), top - 8, x(base), bottom + 2, color=INK, width=1.5)
    svg.text(x(base), top - 12, f"base {fmt(base)}", anchor="middle", weight=600, size=10)
    svg.legend(left, height - 14, [("input moved down", BLUE), ("input moved up", ORANGE)])
    return svg.render()


def histogram(
    title: str,
    series: Sequence[tuple[str, Sequence[float], str]],
    *,
    lo: float,
    hi: float,
    bins: int,
    fmt: Fmt,
    subtitle: str = "",
    markers: Sequence[tuple[float, str]] = (),
    width: int = 760,
    height: int = 340,
) -> str:
    """Overlaid step histograms (share of paths per bin). Values outside [lo, hi] are
    clamped into the edge bins so no path is dropped."""
    svg = Svg(width, height, title, subtitle)
    left, right, bottom = 56, 16, 50
    top = svg.top + 14
    step = (hi - lo) / bins
    shares = []
    for _, values, _ in series:
        counts = [0] * bins
        for v in values:
            k = min(max(int((v - lo) / step), 0), bins - 1)
            counts[k] += 1
        shares.append([c / len(values) for c in counts])
    ymax = max(max(s) for s in shares)
    yt = nice_ticks(0, ymax, 4)
    x = Scale(lo, hi, left, width - right)
    y = Scale(0, yt[-1], height - bottom, top)
    _y_axis(svg, y, yt, left, width - right, lambda v: f"{v * 100:.0f}%")
    for t in nice_ticks(lo, hi, 8):
        if lo <= t <= hi:
            svg.text(x(t), height - bottom + 14, fmt(t), anchor="middle", color=MUTED, size=10)
    for (name, _, color), share in zip(series, shares, strict=True):
        pts = [(x(lo), y(0))]
        for k, s in enumerate(share):
            pts += [(x(lo + k * step), y(s)), (x(lo + (k + 1) * step), y(s))]
        pts.append((x(hi), y(0)))
        poly = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
        svg.add(
            f'<polygon points="{poly}" fill="{color}" fill-opacity="0.18" stroke="{color}" '
            f'stroke-width="1.8"><title>{escape(name)}</title></polygon>'
        )
    for value, label in markers:
        svg.line(x(value), top, x(value), height - bottom, color=INK, dash="5 4", width=1.2)
        svg.text(x(value) + 4, top + 10, label, size=10, weight=600)
    svg.legend(left, height - 10, [(n, c) for n, _, c in series])
    return svg.render()


def scatter(
    title: str,
    points: Sequence[dict],
    *,
    x_label: str,
    y_label: str,
    x_fmt: Fmt,
    y_fmt: Fmt,
    subtitle: str = "",
    width: int = 780,
    height: int = 480,
    legend: Sequence[tuple[str, str]] = (),
) -> str:
    """points: dicts with x, y, r (pixels), color, tip and optional label."""
    svg = Svg(width, height, title, subtitle)
    left, right, bottom = 64, 24, 64
    top = svg.top + 14
    xt = nice_ticks(min(p["x"] for p in points), max(p["x"] for p in points), 6)
    yt = nice_ticks(min(p["y"] for p in points), max(p["y"] for p in points), 5)
    x = Scale(xt[0], xt[-1], left, width - right)
    y = Scale(yt[0], yt[-1], height - bottom, top)
    _y_axis(svg, y, yt, left, width - right, y_fmt)
    for t in xt:
        svg.line(x(t), top, x(t), height - bottom, color=GRID if t else "#9a9a9a")
        svg.text(x(t), height - bottom + 14, x_fmt(t), anchor="middle", color=MUTED, size=10)
    svg.text(
        (left + width - right) / 2, height - bottom + 32, x_label, anchor="middle", color=MUTED
    )
    svg.text(16, (top + height - bottom) / 2, y_label, anchor="middle", color=MUTED, rotate=-90)
    for p in sorted(points, key=lambda p: -p["r"]):
        svg.circle(
            x(p["x"]),
            y(p["y"]),
            p["r"],
            p["color"],
            tip=p.get("tip", ""),
            opacity=p.get("opacity", 0.8),
            stroke=p.get("stroke", "#ffffff"),
        )
    for p in points:
        if p.get("label"):
            svg.text(
                x(p["x"]) + p["r"] + 3,
                y(p["y"]) + 4,
                p["label"],
                size=10,
                weight=p.get("weight", 400),
            )
    if legend:
        svg.legend(left, height - 10, legend)
    return svg.render()


def hbars(
    title: str,
    rows: Sequence[tuple[str, float, str, str]],
    fmt: Fmt,
    *,
    subtitle: str = "",
    width: int = 760,
) -> str:
    """rows: (label, value, color, right-hand note)."""
    row = 26
    height = 96 + len(rows) * row
    svg = Svg(width, height, title, subtitle)
    left, right = 230, 190
    top = svg.top + 16
    ticks = nice_ticks(0, max(v for _, v, _, _ in rows) or 1, 5)
    x = Scale(0, ticks[-1], left, width - right)
    _x_axis(svg, x, ticks, top - 4, top + len(rows) * row, fmt)
    for i, (label, v, color, note) in enumerate(rows):
        yy = top + i * row + 4
        svg.text(left - 8, yy + 13, label, anchor="end")
        svg.rect(x(0), yy, x(v) - x(0), row - 8, color, tip=f"{label}: {fmt(v)}")
        svg.text(x(v) + 5, yy + 13, fmt(v), size=10, weight=600)
        svg.text(width - right + 52, yy + 13, note, size=10, color=MUTED)
    return svg.render()


def lines(
    title: str,
    x_values: Sequence[int],
    series: Sequence[tuple[str, Sequence[tuple[int, float]], str]],
    fmt: Fmt,
    *,
    subtitle: str = "",
    width: int = 720,
    height: int = 320,
    markers: Sequence[tuple[int, str, str]] = (),
) -> str:
    svg = Svg(width, height, title, subtitle)
    left, right, bottom = 60, 90, 46
    top = svg.top + 14
    ys = [v for _, pts, _ in series for _, v in pts]
    yt = nice_ticks(min(ys), max(ys), 5)
    x = Scale(min(x_values), max(x_values), left, width - right)
    y = Scale(yt[0], yt[-1], height - bottom, top)
    _y_axis(svg, y, yt, left, width - right, fmt)
    for xv in x_values:
        svg.text(x(xv), height - bottom + 16, str(xv), anchor="middle", color=MUTED, size=10)
    for xv, _label, color in markers:
        svg.line(x(xv), top, x(xv), height - bottom, color=color, dash="4 4")
    for name, pts, color in series:
        svg.polyline([(x(a), y(b)) for a, b in pts], color)
        for a, b in pts:
            svg.circle(x(a), y(b), 3, color, tip=f"{name} {a}: {fmt(b)}", opacity=1)
        a, b = pts[-1]
        svg.text(x(a) + 8, y(b) + 4, name, color=color, weight=600)
    return svg.render()
