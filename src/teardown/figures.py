"""Every figure in the README and the dashboard, built from analysis results."""

from __future__ import annotations

import math
from pathlib import Path

from . import charts as c
from .analysis import GRID_CUTS, GRID_REVENUE_CHANGES, Teardown
from .metrics import ratio
from .screen import Candidate

PAYBACK_CAP = 30.0  # years; "never" and anything longer land in the last bin


def _m(v: float) -> str:
    if abs(v) >= 1e9:
        return f"${v / 1e9:.2f}B"
    return f"${v / 1e6:.0f}M"


def _pct(v: float) -> str:
    return f"{v * 100:.0f}%"


def _yrs(v: float) -> str:
    return f"{v:.0f}y"


def revenue_history(ts: list[Teardown]) -> str:
    years = sorted({m.year for t in ts for m in t.metrics if m.year >= 2017})
    series = [
        (
            t.deal.name,
            [(m.year, m.revenue) for m in t.metrics if m.year >= 2017],
            c.DEAL_COLORS.get(t.deal.name, c.BLUE),
        )
        for t in ts
    ]
    return c.lines(
        "Revenue before the deal",
        years,
        series,
        _m,
        subtitle="Annual revenue from 10-K filings; all three had stopped growing",
    )


def cost_structure(ts: list[Teardown]) -> str:
    rows = []
    for t in ts:
        b = t.base
        r = b.get("revenue")
        parts = [("Cost of revenue", (r - b.gross_profit) / r, c.GREY)]
        lines = b.opex_lines
        names = {
            "research_development": ("R&D", c.BLUE),
            "sales_marketing": ("Sales & marketing", c.ORANGE),
            "general_admin": ("G&A", c.PURPLE),
            "sga": ("SG&A", c.ORANGE),
        }
        for key, value in lines.items():
            label, color = names[key]
            parts.append((label, value / r, color))
        other = b.other_operating_items or 0.0
        if other > 0:
            parts.append(("One-offs", other / r, c.GOLD))
        margin = ratio(b.get("operating_income"), r)
        rows.append((f"{t.deal.name} FY{b.year % 100}", parts, margin))
    return c.stacked_cost_bars(
        "Where each dollar of revenue went",
        rows,
        subtitle="Costs as a share of revenue in the last year before the deal",
    )


def ev_bridge(t: Teardown) -> str:
    v = t.valuation
    steps = [
        ("Deal price (equity)", v.equity_value, "total"),
        ("Cash & investments acquired", -v.liquid_assets, "delta"),
    ]
    if v.customer_funds_owed:
        steps.append(("Cash owed to customers", v.customer_funds_owed, "delta"))
    if v.debt:
        steps.append(("Debt taken on", v.debt, "delta"))
    steps.append(("Enterprise value", v.enterprise_value, "total"))
    return c.waterfall(
        f"{t.deal.name}: from headline price to enterprise value",
        steps,
        _m,
        subtitle=f"EV = equity price − usable cash + debt (balances at the end of FY{t.base.year})",
    )


def margins(ts: list[Teardown]) -> str:
    cats = [t.deal.name for t in ts]
    ms = [t.base_metrics for t in ts]
    return c.grouped_bars(
        "Stock-based pay hides costs",
        cats,
        [
            ("Operating margin (GAAP)", [m.operating_margin for m in ms], c.RED),
            ("Excluding stock-based pay", [m.operating_margin_ex_sbc for m in ms], c.GOLD),
            ("Free-cash-flow margin", [m.fcf_margin for m in ms], c.GREEN),
        ],
        lambda v: f"{v * 100:.0f}%",
        subtitle="Last year before each deal. A private owner pays stock-based pay in cash.",
        value_labels=True,
    )


def payback_heatmap(t: Teardown) -> str:
    return c.heatmap(
        f"{t.deal.name}: years to earn back the price",
        [f"Revenue {rc * 100:+.0f}%" for rc in GRID_REVENUE_CHANGES],
        [f"Cut {cut * 100:.0f}%" for cut in GRID_CUTS],
        t.grid,
        lambda v: "50+" if v > 50 else f"{v:.1f}",
        subtitle="Equal cut to R&D, S&M and G&A (columns) vs revenue change (rows)",
        good=3.0,
        bad=20.0,
    )


def tornado_chart(t: Teardown) -> str:
    sc, pf = t.scenarios[1]
    bars = [(b.label, b.low, b.high) for b in t.tornado]
    return c.tornado(
        f"{t.deal.name}: what moves the payback most",
        bars,
        pf.payback_years or PAYBACK_CAP,
        lambda v: f"{v:.0f}y",
        subtitle=f"'{sc.name}' scenario; one input moved at a time",
        cap=PAYBACK_CAP,
    )


def payback_distribution(ts: list[Teardown]) -> str:
    series = [
        (
            t.deal.name,
            [min(p, PAYBACK_CAP) for p in t.monte_carlo.paybacks],
            c.DEAL_COLORS.get(t.deal.name, c.BLUE),
        )
        for t in ts
    ]
    a = ts[0].assumptions
    return c.histogram(
        "Monte Carlo: how long to earn the price back?",
        series,
        lo=0,
        hi=PAYBACK_CAP,
        bins=30,
        fmt=_yrs,
        subtitle=f"{a.paths:,} paths per deal; last bin = {PAYBACK_CAP:.0f}+ years or never",
        markers=[(7, "7-year target")],
    )


def irr_distribution(ts: list[Teardown]) -> str:
    series = [
        (
            t.deal.name,
            [min(max(r, -0.3), 0.5) for r in t.irrs],
            c.DEAL_COLORS.get(t.deal.name, c.BLUE),
        )
        for t in ts
    ]
    return c.histogram(
        "Monte Carlo: return on the deal (IRR over 7 years)",
        series,
        lo=-0.3,
        hi=0.5,
        bins=32,
        fmt=_pct,
        subtitle="Cuts ramp in over 2 years, then exit at 8-14x free cash flow",
        markers=[(0.0, "break-even"), (0.10, "10% hurdle")],
    )


def screen_map(cands: list[Candidate], ts: list[Teardown], top: int) -> str:
    leaders = {id(x) for x in cands[:top]}
    pts = []
    for cand in cands:
        f = cand.features
        p = cand.payback.probability
        pts.append(
            {
                "x": f["growth"],
                "y": math.exp(f["log_ev_revenue"]),
                "r": 3 + 2.2 * math.sqrt(cand.revenue / 1e8),
                "color": c.diverging(1 - p),
                "tip": f"{cand.name} ({cand.ticker}): P={p:.0%}, similarity {cand.similarity:.2f}",
                "label": cand.ticker if id(cand) in leaders else "",
            }
        )
    for t in ts:
        pts.append(
            {
                "x": t.base_metrics.revenue_growth or 0.0,
                "y": t.valuation.ev_to_revenue,
                "r": 3 + 2.2 * math.sqrt(t.base.get("revenue") / 1e8),
                "color": "#ffffff",
                "stroke": c.INK,
                "opacity": 0.0,
                "label": t.deal.name,
                "weight": 700,
                "tip": f"{t.deal.name} (past deal)",
            }
        )
    return c.scatter(
        "Who could be next? The market through this buyer's lens",
        pts,
        x_label="Revenue growth, last fiscal year",
        y_label="Enterprise value / revenue at an 80% premium",
        x_fmt=lambda v: f"{v * 100:.0f}%",
        y_fmt=lambda v: f"{v:.0f}x",
        subtitle="Bubble size = revenue; colour = chance of a ≤7-year payback "
        "(green high, red low); outlined = past deals",
        legend=[("likely payback", c.GREEN), ("unlikely", c.RED)],
    )


def screen_ranking(cands: list[Candidate], top: int) -> str:
    rows = [
        (
            f"{x.name[:26]} ({x.ticker})",
            x.score,
            c.DEAL_COLORS.get(x.nearest_deal, c.BLUE),
            f"P {x.payback.probability:.0%} · like {x.nearest_deal}",
        )
        for x in cands[:top]
    ]
    return c.hbars(
        "Screen ranking: resemblance × chance of payback",
        rows,
        lambda v: f"{v:.2f}",
        subtitle="Colour = the past deal each company most resembles",
    )


def build_figures(ts: list[Teardown], cands: list[Candidate], top: int) -> dict[str, str]:
    figs = {
        "revenue_history": revenue_history(ts),
        "cost_structure": cost_structure(ts),
        "margins": margins(ts),
        "payback_distribution": payback_distribution(ts),
        "irr_distribution": irr_distribution(ts),
    }
    for t in ts:
        key = t.deal.key
        figs[f"ev_bridge_{key}"] = ev_bridge(t)
        figs[f"payback_heatmap_{key}"] = payback_heatmap(t)
        figs[f"tornado_{key}"] = tornado_chart(t)
    if cands:
        figs["screen_map"] = screen_map(cands, ts, 6)
        figs["screen_ranking"] = screen_ranking(cands, top)
    return figs


def write_figures(figs: dict[str, str], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, svg in figs.items():
        (out_dir / f"{name}.svg").write_text(svg)
