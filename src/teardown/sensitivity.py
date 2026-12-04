"""How payback responds to each assumption: exact derivatives and a tornado chart table.

With revenue R, base gross margin g, revenue change rho, margin change dg, cost lines L_i
with cuts c_i, tax rate t and non-cash add-back A:

    OP  = R (1 + rho) (g + dg) - sum_i L_i (1 - c_i)
    FCF = (1 - t) OP + A                        (when OP > 0)
    P   = EV / FCF                              (payback in years)

so dP/dx = -(EV / FCF^2) dFCF/dx for every input x, with

    dFCF/drho = (1 - t) R (g + dg)      dFCF/dc_i = (1 - t) L_i
    dFCF/ddg  = (1 - t) R (1 + rho)     dFCF/dt   = -OP
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from .metrics import ratio
from .scenario import Scenario, apply
from .statements import AnnualStatement


def payback_gradient(sc: Scenario, base: AnnualStatement, ev: float) -> dict[str, float] | None:
    """Exact partial derivatives of payback (years per unit of each input). None if no payback."""
    pf = apply(sc, base, ev)
    if pf.payback_years is None or pf.operating_profit <= 0:
        return None
    revenue = base.get("revenue")
    g = ratio(base.gross_profit, revenue)
    k = -ev / pf.free_cash_flow**2
    grad = {
        "revenue_change": k * (1 - sc.tax_rate) * revenue * (g + sc.gross_margin_change),
        "gross_margin_change": k * (1 - sc.tax_rate) * revenue * (1 + sc.revenue_change),
        "tax_rate": k * -pf.operating_profit,
    }
    for line, value in base.opex_lines.items():
        name = "sga_cut" if line == "sga" else f"{line}_cut"
        grad[name] = k * (1 - sc.tax_rate) * value
    return grad


def elasticities(sc: Scenario, base: AnnualStatement, ev: float) -> dict[str, float] | None:
    """% change in payback per 1% change in each input (only for non-zero inputs)."""
    grad = payback_gradient(sc, base, ev)
    if grad is None:
        return None
    payback = apply(sc, base, ev).payback_years
    out = {}
    for name, d in grad.items():
        x = getattr(sc, name, None)
        if x:
            out[name] = d * x / payback
    return out


@dataclass(frozen=True)
class TornadoBar:
    label: str
    low: float | None  # payback with the input moved down
    high: float | None  # payback with the input moved up


SHOCKS = [
    ("Revenue change ±5 pts", "revenue_change", 0.05),
    ("Gross margin ±2 pts", "gross_margin_change", 0.02),
    ("R&D cut ±10 pts", "research_development_cut", 0.10),
    ("S&M cut ±10 pts", "sales_marketing_cut", 0.10),
    ("G&A cut ±10 pts", "general_admin_cut", 0.10),
    ("Tax rate ±5 pts", "tax_rate", 0.05),
]


def tornado(sc: Scenario, base: AnnualStatement, ev: float) -> list[TornadoBar]:
    """Payback after moving one input at a time; bars sorted widest first."""
    bars = []
    for label, field, step in SHOCKS:
        value = getattr(sc, field)
        results = []
        for v in (value - step, value + step):
            if field.endswith("_cut") or field == "tax_rate":
                v = min(max(v, 0.0), 0.99)
            results.append(apply(replace(sc, **{field: v}), base, ev).payback_years)
        bars.append(TornadoBar(label, *results))

    def width(b: TornadoBar) -> float:
        cap = 100.0
        return abs((b.low or cap) - (b.high or cap))

    return sorted(bars, key=width, reverse=True)
