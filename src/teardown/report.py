"""Markdown report per company and one static HTML page comparing all of them."""

from __future__ import annotations

import html
import math

from .analysis import GRID_CUTS, GRID_REVENUE_CHANGES, Teardown
from .montecarlo import Assumptions, quantile
from .screen import Candidate, ScreenConfig


def money(value: float | None) -> str:
    if value is None:
        return "—"
    sign = "-" if value < 0 else ""
    value = abs(value)
    if value >= 1e9:
        return f"{sign}${value / 1e9:.2f}B"
    if value >= 1e6:
        return f"{sign}${value / 1e6:.1f}M"
    return f"{sign}${value:,.0f}"


def pct(value: float | None) -> str:
    if value is None:
        return "—"
    shown = round(value * 100, 1) + 0.0  # + 0.0 turns -0.0 into 0.0
    return f"{shown:.1f}%"


def mult(value: float | None) -> str:
    if value is None:
        return "—"
    return "n/m" if value < 0 else f"{value:.1f}x"


def years(value: float | None) -> str:
    if value is None or math.isinf(value):
        return "never"
    return f"{value:.1f} yrs"


def _table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def observations(t: Teardown) -> list[str]:
    """Plain-language facts computed from the numbers; no opinions."""
    m, v = t.base_metrics, t.valuation
    notes = []
    if t.revenue_cagr is not None:
        notes.append(
            f"Revenue grew {pct(t.revenue_cagr)} a year over the {t.cagr_years} years "
            f"to FY{t.base.year}; growth in FY{t.base.year} was {pct(m.revenue_growth)}."
        )
    lines = {
        "Sales & marketing": m.sales_marketing_pct,
        "R&D": m.rnd_pct,
        "G&A": m.general_admin_pct,
    }
    biggest = max(lines, key=lambda k: lines[k] or 0)
    notes.append(
        f"{biggest} was the largest cost line at {pct(lines[biggest])} of revenue; "
        f"the three opex lines together took {pct(t.base.recurring_opex / m.revenue)}."
    )
    if m.sbc_pct is not None:
        notes.append(
            f"Stock-based compensation was {pct(m.sbc_pct)} of revenue: operating margin is "
            f"{pct(m.operating_margin)} with it and {pct(m.operating_margin_ex_sbc)} without it."
        )
    debt = f"took on {money(v.debt)} of debt" if v.debt else "took on no debt"
    owed = (
        f" ({money(v.customer_funds_owed)} of it owed to customers, so not really the buyer's)"
        if v.customer_funds_owed
        else ""
    )
    notes.append(
        f"The buyer paid {money(v.equity_value)} for the equity, got {money(v.liquid_assets)} "
        f"of cash and short-term investments{owed} and {debt}, so the business itself cost "
        f"about {money(v.enterprise_value)} ({mult(v.ev_to_revenue)} revenue)."
    )
    if m.fcf is not None and v.enterprise_value > 0:
        if m.fcf > 0:
            notes.append(
                f"At the FY{t.base.year} free cash flow of {money(m.fcf)}, the price would take "
                f"{years(v.ev_to_fcf)} to earn back ({pct(m.fcf / v.enterprise_value)} a year)."
            )
        else:
            notes.append(
                f"FY{t.base.year} free cash flow was negative ({money(m.fcf)}), so the price could "
                "not be earned back without changing the business."
            )
    for target, cut in t.required_cuts.items():
        if cut is None:
            text = "not reachable even with zero opex"
        elif cut == 0:
            text = "reachable with no cuts"
        else:
            text = f"needs an equal {pct(cut)} cut to R&D, S&M and G&A"
        notes.append(f"With flat revenue, a {target}-year payback {text}.")
    return notes


def markdown_report(t: Teardown) -> str:
    d, v = t.deal, t.valuation
    out = [
        f"# {d.name}: acquisition teardown",
        "",
        f"Bending Spoons agreed to buy {d.name} on {d.announced} for ${d.price_per_share:.2f} per "
        f"share in cash, about {money(d.equity_value)} for the equity "
        f"([source]({d.source})). Figures below come from {d.name}'s own 10-K filings "
        f"(SEC XBRL data); FY{d.base_year} is the last full year reported before the deal.",
        "",
        "## Key findings",
        "",
        *[f"- {line}" for line in observations(t)],
        "",
        "## Financial history",
        "",
    ]
    ms = t.metrics[-7:]
    rows = [
        ("Revenue", [money(m.revenue) for m in ms]),
        ("Revenue growth", [pct(m.revenue_growth) for m in ms]),
        ("Gross margin", [pct(m.gross_margin) for m in ms]),
        ("R&D / revenue", [pct(m.rnd_pct) for m in ms]),
        ("S&M / revenue", [pct(m.sales_marketing_pct) for m in ms]),
        ("G&A / revenue", [pct(m.general_admin_pct) for m in ms]),
        ("Operating margin", [pct(m.operating_margin) for m in ms]),
        ("SBC / revenue", [pct(m.sbc_pct) for m in ms]),
        ("Op. margin excl. SBC", [pct(m.operating_margin_ex_sbc) for m in ms]),
        ("Free cash flow", [money(m.fcf) for m in ms]),
        ("FCF margin", [pct(m.fcf_margin) for m in ms]),
        ("Rule of 40 (growth + FCF margin)", [pct(m.rule_of_40) for m in ms]),
    ]
    header = ["", *[f"FY{m.year}" + (" (base)" if m.year == d.base_year else "") for m in ms]]
    out += [_table(header, [[name, *vals] for name, vals in rows]), ""]

    out += [
        "## What the buyer paid",
        "",
        _table(
            ["Item", f"FY{d.base_year}"],
            [
                ["Equity value (deal price)", money(v.equity_value)],
                ["− Cash and short-term investments", money(v.liquid_assets)],
                ["+ Cash owed to customers (held, not owned)", money(v.customer_funds_owed)],
                ["+ Debt", money(v.debt)],
                ["= Enterprise value", money(v.enterprise_value)],
                ["EV / revenue", mult(v.ev_to_revenue)],
                ["EV / gross profit", mult(v.ev_to_gross_profit)],
                ["EV / free cash flow", mult(v.ev_to_fcf)],
                ["EV / operating income excl. SBC", mult(v.ev_to_operating_income_ex_sbc)],
            ],
        ),
        "",
        "## Turnaround scenarios",
        "",
        "Illustrative assumptions applied to the base year, not Bending Spoons' actual plan. "
        "Stock-based pay is kept as a cost (a private owner pays it in cash); one-off charges "
        "are excluded; free cash flow = operating profit after 25% tax + amortisation of "
        "acquired intangibles (depreciation assumed equal to maintenance capex).",
        "",
    ]
    rows = []
    for sc, pf in t.scenarios:
        rows.append(
            [
                sc.name,
                pct(sc.revenue_change),
                f"{pct(sc.research_development_cut)} / {pct(sc.sales_marketing_cut)} / "
                f"{pct(sc.general_admin_cut)}",
                money(pf.revenue),
                pct(pf.operating_margin),
                money(pf.free_cash_flow),
                years(pf.payback_years),
            ]
        )
    out += [
        _table(
            [
                "Scenario",
                "Revenue change",
                "Cuts R&D / S&M / G&A",
                "Revenue",
                "Op. margin",
                "FCF",
                "EV payback",
            ],
            rows,
        ),
        "",
        "## Sensitivity: EV payback in years",
        "",
        "Rows change revenue; columns apply the same cut to R&D, S&M and G&A.",
        "",
    ]
    grid_rows = [
        [f"Revenue {pct(rc)}", *[years(x).replace(" yrs", "") for x in row]]
        for rc, row in zip(GRID_REVENUE_CHANGES, t.grid, strict=True)
    ]
    out += [_table(["", *[f"Cut {pct(c)}" for c in GRID_CUTS]], grid_rows), ""]
    out += uncertainty_section(t)
    if d.notes:
        out += ["## Caveats", "", d.notes, ""]
    return "\n".join(out)


INPUT_NAMES = {
    "revenue_change": "Revenue change",
    "gross_margin_change": "Gross margin change",
    "research_development_cut": "R&D cut",
    "sales_marketing_cut": "S&M cut",
    "general_admin_cut": "G&A cut",
    "sga_cut": "SG&A cut",
    "tax_rate": "Tax rate",
}


def uncertainty_section(t: Teardown) -> list[str]:
    a, mc = t.assumptions, t.monte_carlo
    irrs = t.irrs
    sens_name = t.scenarios[1][0].name if len(t.scenarios) > 1 else t.scenarios[0][0].name
    out = [
        "## Uncertainty: Monte Carlo",
        "",
        f"{a.paths:,} simulated outcomes (seed {a.seed}). Each draws a revenue change "
        f"~ Normal({pct(a.revenue_mean)}, {pct(a.revenue_sd)}), a gross-margin change "
        f"~ Normal({pct(a.margin_mean)}, {pct(a.margin_sd)}) and an equal opex cut "
        f"~ Triangular({pct(a.cut_low)}, {pct(a.cut_mode)}, {pct(a.cut_high)}).",
        "",
        _table(
            ["Measure", "Value"],
            [
                ["P(payback ≤ 7 years)", f"{pct(mc.probability)} ± {pct(mc.standard_error)}"],
                [
                    "Payback, 10th / 50th / 90th percentile",
                    f"{years(mc.p10)} / {years(mc.p50)} / {years(mc.p90)}",
                ],
                [
                    "IRR over 7 years, 10th / 50th / 90th percentile",
                    f"{pct(quantile(irrs, 0.1))} / {pct(quantile(irrs, 0.5))} / "
                    f"{pct(quantile(irrs, 0.9))}",
                ],
                ["P(IRR ≥ 10%)", pct(sum(r >= 0.10 for r in irrs) / len(irrs))],
            ],
        ),
        "",
        f"## Sensitivity of the '{sens_name}' payback",
        "",
    ]
    if t.elasticities:
        rows = [
            [INPUT_NAMES.get(k, k), f"{v:+.2f}"]
            for k, v in sorted(t.elasticities.items(), key=lambda kv: -abs(kv[1]))
        ]
        out += [
            "Elasticity = % change in payback for a 1% change in the input (exact derivative).",
            "",
            _table(["Input", "Elasticity"], rows),
            "",
        ]
    rows = [[b.label, years(b.low), years(b.high)] for b in t.tornado]
    out += [_table(["Input moved", "Payback (down)", "Payback (up)"], rows), ""]
    return out


def screen_markdown(cands: list[Candidate], cfg: ScreenConfig, a: Assumptions) -> str:
    as_of = max((c.price_date for c in cands), default="n/a")
    out = [
        "# Who could be next? A screen of listed companies",
        "",
        "> Output of a quantitative screen, not a prediction or investment advice. "
        "It does not know about pending deals, legal constraints or a company's willingness "
        "to sell.",
        "",
        f"Prices as of {as_of}. Fundamentals: each company's latest fiscal year in SEC "
        f"filings; cash and debt from the latest quarter. Offer price = market value + "
        f"{pct(cfg.premium)} premium.",
        "",
        f"**Filters:** software/internet industry codes, US annual filer (10-K), revenue "
        f"{money(cfg.min_revenue)}–{money(cfg.max_revenue)}, gross margin ≥ "
        f"{pct(cfg.min_gross_margin)}, R&D ≥ {pct(cfg.min_rnd_pct)} of revenue, growth ≤ "
        f"{pct(cfg.max_growth)}, offer ≤ {money(cfg.max_offer_equity)}. "
        f"{len(cands)} companies passed.",
        "",
        "**Score** = resemblance to past deals (Gaussian kernel, 0–1) × probability of a "
        f"≤{cfg.payback_target:.0f}-year payback ({a.paths:,} Monte Carlo paths).",
        "",
    ]
    rows = []
    for i, c in enumerate(cands[: cfg.top], 1):
        f = c.features
        rows.append(
            [
                str(i),
                f"{c.name} ({c.ticker})",
                money(c.revenue),
                pct(f["growth"]),
                pct(f["gross_margin"]),
                pct(f["opex_pct"]),
                pct(f["sbc_pct"]),
                money(c.market_cap),
                money(c.enterprise_value),
                mult(math.exp(f["log_ev_revenue"])),
                "none" if c.required_cut == 0 else pct(c.required_cut) if c.required_cut else "n/a",
                pct(c.payback.probability),
                f"{c.similarity:.2f}",
                c.nearest_deal,
                f"{c.score:.3f}",
            ]
        )
    out += [
        _table(
            [
                "#",
                "Company",
                "Revenue",
                "Growth",
                "Gross margin",
                "Opex",
                "SBC",
                "Market cap",
                "EV at offer",
                "EV/rev",
                "Cut for 7y",
                "P(≤7y)",
                "Resemblance",
                "Closest deal",
                "Score",
            ],
            rows,
        ),
        "",
        "Opex = R&D + S&M + G&A as % of revenue (includes stock-based pay). "
        "Cut for 7y = equal cut to those lines needed for a 7-year payback with flat revenue.",
        "",
    ]
    return "\n".join(out)


def screen_csv(cands: list[Candidate]) -> str:
    header = [
        "rank",
        "ticker",
        "name",
        "cik",
        "sic",
        "revenue",
        "growth",
        "gross_margin",
        "opex_pct",
        "sbc_pct",
        "price",
        "price_date",
        "market_cap",
        "enterprise_value",
        "ev_revenue",
        "required_cut_7y",
        "p_payback_7y",
        "similarity",
        "nearest_deal",
        "score",
    ]
    lines = [",".join(header)]
    for i, c in enumerate(cands, 1):
        f = c.features
        row = [
            i,
            c.ticker,
            '"' + c.name.replace('"', "'") + '"',
            c.snapshot.listing.cik,
            c.snapshot.sic,
            round(c.revenue),
            round(f["growth"], 4),
            round(f["gross_margin"], 4),
            round(f["opex_pct"], 4),
            round(f["sbc_pct"], 4),
            c.price,
            c.price_date,
            round(c.market_cap),
            round(c.enterprise_value),
            round(math.exp(f["log_ev_revenue"]), 3),
            "" if c.required_cut is None else round(c.required_cut, 4),
            round(c.payback.probability, 4),
            round(c.similarity, 4),
            c.nearest_deal,
            round(c.score, 4),
        ]
        lines.append(",".join(str(x) for x in row))
    return "\n".join(lines) + "\n"


# ---------- HTML dashboard ----------

CSS = """
body{font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;margin:0;
background:#f4f4f1;color:#1d1d1f}
main{max-width:1100px;margin:0 auto;padding:32px 20px 64px}
h1{font-size:30px;margin:0 0 4px}h2{margin-top:44px;font-size:22px}
.sub{color:#666;margin:0 0 24px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(480px,1fr));gap:16px}
.fig svg{width:100%;height:auto;border:1px solid #e4e4e0;border-radius:8px}
table{border-collapse:collapse;width:100%;font-size:13px;background:#fff;margin:12px 0}
th,td{padding:6px 8px;border-bottom:1px solid #eee;text-align:right}
th:first-child,td:first-child{text-align:left}
th{background:#fafafa;font-weight:600}
ul{padding-left:20px}li{margin:4px 0}
.note{color:#666;font-size:13px}
"""


def _html_table(header: list[str], rows: list[list[str]]) -> str:
    head = "".join(f"<th>{html.escape(h)}</th>" for h in header)
    body = "".join(
        "<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in row) + "</tr>" for row in rows
    )
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def _figs(figs: dict[str, str], names: list[str]) -> str:
    inner = "".join(f'<div class="fig">{figs[n]}</div>' for n in names if n in figs)
    return f'<div class="grid">{inner}</div>'


def html_report(
    teardowns: list[Teardown],
    figs: dict[str, str] | None = None,
    cands: list[Candidate] | None = None,
    top: int = 15,
) -> str:
    figs = figs or {}
    summary_rows = []
    for t in teardowns:
        m, v, mc = t.base_metrics, t.valuation, t.monte_carlo
        summary_rows.append(
            [
                t.deal.name,
                t.deal.announced,
                money(v.equity_value),
                money(v.enterprise_value),
                mult(v.ev_to_revenue),
                pct(m.revenue_growth),
                pct(m.operating_margin_ex_sbc),
                pct(m.fcf_margin),
                pct(mc.probability),
                pct(quantile(t.irrs, 0.5)),
            ]
        )
    parts = [
        "<h1>What did Bending Spoons buy, and what could it buy next?</h1>",
        '<p class="sub">Three past deals read from 10-K filings, and a screen of the listed '
        "market through the same lens. All figures from SEC XBRL data; scenarios and the screen "
        "are illustrative. Enterprise value = deal price − usable cash + debt.</p>",
        _html_table(
            [
                "Company",
                "Announced",
                "Equity value",
                "Enterprise value",
                "EV / revenue",
                "Growth",
                "Op. margin excl. SBC",
                "FCF margin",
                "P(payback ≤ 7y)",
                "Median IRR",
            ],
            summary_rows,
        ),
        "<h2>The past deals</h2>",
        _figs(figs, ["revenue_history", "margins", "cost_structure"]),
        "<h2>From headline price to enterprise value</h2>",
        _figs(figs, [f"ev_bridge_{t.deal.key}" for t in teardowns]),
        "<h2>Turnaround economics</h2>",
        _figs(
            figs,
            [f"payback_heatmap_{t.deal.key}" for t in teardowns]
            + [f"tornado_{t.deal.key}" for t in teardowns],
        ),
        "<h2>Uncertainty</h2>",
        _figs(figs, ["payback_distribution", "irr_distribution"]),
    ]
    for t in teardowns:
        caveat = f'<p class="note">{html.escape(t.deal.notes)}</p>' if t.deal.notes else ""
        parts.append(
            f"<h2>{html.escape(t.deal.name)}: key findings</h2><ul>"
            + "".join(f"<li>{html.escape(x)}</li>" for x in observations(t))
            + "</ul>"
            + caveat
            + f'<p class="note">Deal source: <a href="{html.escape(t.deal.source)}">'
            f"{html.escape(t.deal.source)}</a></p>"
        )
    if cands:
        parts += [
            "<h2>Who could be next?</h2>",
            '<p class="note">A quantitative screen, not a prediction or investment advice.</p>',
            _figs(figs, ["screen_map", "screen_ranking"]),
            _html_table(
                [
                    "#",
                    "Company",
                    "Revenue",
                    "Growth",
                    "Market cap",
                    "EV at offer",
                    "P(≤7y)",
                    "Resemblance",
                    "Closest deal",
                ],
                [
                    [
                        str(i),
                        f"{c.name} ({c.ticker})",
                        money(c.revenue),
                        pct(c.features["growth"]),
                        money(c.market_cap),
                        money(c.enterprise_value),
                        pct(c.payback.probability),
                        f"{c.similarity:.2f}",
                        c.nearest_deal,
                    ]
                    for i, c in enumerate(cands[:top], 1)
                ],
            ),
        ]
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>Acquisition teardown</title>"
        f"<style>{CSS}</style></head><body><main>" + "".join(parts) + "</main></body></html>"
    )
