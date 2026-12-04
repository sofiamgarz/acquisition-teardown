"""A simple, transparent turnaround model: reshape revenue and the cost base, see the cash.

Modelling choices (all deliberate, all visible in the report):
- Stock-based compensation stays inside the cost lines. A private owner has to pay
  people in cash instead, so treating it as free would flatter every scenario.
- Restructuring, impairment and other one-off items are dropped from the run-rate.
- Run-rate free cash flow = operating profit after tax + amortisation of acquired
  intangibles. That amortisation is a non-cash charge for past acquisitions; ordinary
  depreciation is assumed to equal the capex needed to maintain the business. When a
  company reports amortisation as its own line it is already outside the cost lines
  kept here, so only the part not covered by those "other operating items" is added back.
- Cash taxes apply only to positive operating profit; no credit for loss carry-forwards.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

from .metrics import ratio
from .statements import AnnualStatement

OPEX_LINES = ("research_development", "sales_marketing", "general_admin")


@dataclass(frozen=True)
class Scenario:
    name: str
    revenue_change: float = 0.0  # e.g. -0.05: price rises lose 5% of revenue net
    gross_margin_change: float = 0.0  # percentage points, e.g. 0.02
    research_development_cut: float = 0.0  # share of the line removed
    sales_marketing_cut: float = 0.0
    general_admin_cut: float = 0.0
    tax_rate: float = 0.25

    def __post_init__(self) -> None:
        for line in OPEX_LINES:
            cut = getattr(self, f"{line}_cut")
            if not 0.0 <= cut <= 1.0:
                raise ValueError(f"{line}_cut must be between 0 and 1, got {cut}")
        if self.revenue_change <= -1.0:
            raise ValueError("revenue_change must be above -100%")
        if not 0.0 <= self.tax_rate < 1.0:
            raise ValueError("tax_rate must be in [0, 1)")

    def cut_for(self, line: str) -> float:
        """Cut for one cost line. A combined SG&A line gets the average of the S&M and G&A cuts."""
        if line == "sga":
            return (self.sales_marketing_cut + self.general_admin_cut) / 2
        return getattr(self, f"{line}_cut")


def load_scenarios(path: Path) -> dict[str, Scenario]:
    data = tomllib.loads(path.read_text())
    return {key: Scenario(name=fields.pop("name", key), **fields) for key, fields in data.items()}


@dataclass(frozen=True)
class ProForma:
    revenue: float
    gross_profit: float
    opex: dict[str, float]
    operating_profit: float
    operating_margin: float
    free_cash_flow: float
    fcf_margin: float
    payback_years: float | None  # None when the business burns cash
    fcf_yield: float | None


def _cash_after_tax(operating_profit: float, tax_rate: float) -> float:
    return operating_profit * (1 - tax_rate) if operating_profit > 0 else operating_profit


def _non_cash_addback(base: AnnualStatement) -> float:
    amortisation = base.get("intangible_amortization") or 0.0
    excluded_already = max(base.other_operating_items or 0.0, 0.0)
    return max(amortisation - excluded_already, 0.0)


def apply(scenario: Scenario, base: AnnualStatement, enterprise_value: float) -> ProForma:
    base_revenue = base.get("revenue")
    base_gm = ratio(base.gross_profit, base_revenue)
    lines = base.opex_lines
    if base_gm is None or lines is None:
        raise ValueError(f"{base.year}: statement lacks gross profit or opex lines")

    revenue = base_revenue * (1 + scenario.revenue_change)
    gross_profit = revenue * min(base_gm + scenario.gross_margin_change, 1.0)
    opex = {line: value * (1 - scenario.cut_for(line)) for line, value in lines.items()}
    operating_profit = gross_profit - sum(opex.values())
    fcf = _cash_after_tax(operating_profit, scenario.tax_rate) + _non_cash_addback(base)
    return ProForma(
        revenue=revenue,
        gross_profit=gross_profit,
        opex=opex,
        operating_profit=operating_profit,
        operating_margin=operating_profit / revenue,
        free_cash_flow=fcf,
        fcf_margin=fcf / revenue,
        payback_years=enterprise_value / fcf if fcf > 0 and enterprise_value > 0 else None,
        fcf_yield=ratio(fcf, enterprise_value) if enterprise_value > 0 else None,
    )


def required_uniform_cut(
    base: AnnualStatement,
    enterprise_value: float,
    target_payback_years: float,
    *,
    revenue_change: float = 0.0,
    gross_margin_change: float = 0.0,
    tax_rate: float = 0.25,
) -> float | None:
    """Smallest equal cut to all three opex lines that pays back the EV in the target time.

    Returns 0.0 if no cut is needed and None if even removing all opex is not enough.
    """
    template = Scenario("solve", revenue_change, gross_margin_change, tax_rate=tax_rate)
    no_cut = apply(template, base, enterprise_value)
    target_fcf = enterprise_value / target_payback_years
    needed_operating_profit = (target_fcf - _non_cash_addback(base)) / (1 - tax_rate)
    total_opex = sum(no_cut.opex.values())
    cut = 1 - (no_cut.gross_profit - needed_operating_profit) / total_opex
    if cut > 1:
        return None
    return max(cut, 0.0)


def payback_grid(
    base: AnnualStatement,
    enterprise_value: float,
    revenue_changes: list[float],
    uniform_cuts: list[float],
    *,
    gross_margin_change: float = 0.0,
    tax_rate: float = 0.25,
) -> list[list[float | None]]:
    """Payback years for each (revenue change, equal opex cut) pair; rows follow revenue_changes."""
    return [
        [
            apply(
                Scenario("grid", rc, gross_margin_change, cut, cut, cut, tax_rate),
                base,
                enterprise_value,
            ).payback_years
            for cut in uniform_cuts
        ]
        for rc in revenue_changes
    ]
