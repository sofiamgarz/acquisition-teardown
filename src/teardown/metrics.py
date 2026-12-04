"""Ratios an acquirer looks at first: growth, margins, cost structure, cash generation."""

from __future__ import annotations

from dataclasses import dataclass

from .statements import AnnualStatement


def ratio(numerator: float | None, denominator: float | None) -> float | None:
    if numerator is None or denominator in (None, 0):
        return None
    return numerator / denominator


@dataclass(frozen=True)
class YearMetrics:
    year: int
    revenue: float
    revenue_growth: float | None
    gross_margin: float | None
    rnd_pct: float | None
    sales_marketing_pct: float | None
    general_admin_pct: float | None
    operating_margin: float | None
    sbc_pct: float | None
    operating_margin_ex_sbc: float | None
    fcf: float | None
    fcf_margin: float | None
    rule_of_40: float | None


def compute_metrics(statements: list[AnnualStatement]) -> list[YearMetrics]:
    out: list[YearMetrics] = []
    previous: AnnualStatement | None = None
    for s in statements:
        revenue = s.get("revenue")
        growth = None
        if previous is not None and previous.year == s.year - 1:
            growth = ratio(revenue - previous.get("revenue"), previous.get("revenue"))
        op_income, sbc = s.get("operating_income"), s.get("stock_compensation")
        op_ex_sbc = None if op_income is None or sbc is None else op_income + sbc
        fcf_margin = ratio(s.free_cash_flow, revenue)
        out.append(
            YearMetrics(
                year=s.year,
                revenue=revenue,
                revenue_growth=growth,
                gross_margin=ratio(s.gross_profit, revenue),
                rnd_pct=ratio(s.get("research_development"), revenue),
                sales_marketing_pct=ratio(s.get("sales_marketing"), revenue),
                general_admin_pct=ratio(s.get("general_admin"), revenue),
                operating_margin=ratio(op_income, revenue),
                sbc_pct=ratio(sbc, revenue),
                operating_margin_ex_sbc=ratio(op_ex_sbc, revenue),
                fcf=s.free_cash_flow,
                fcf_margin=fcf_margin,
                rule_of_40=None if growth is None or fcf_margin is None else growth + fcf_margin,
            )
        )
        previous = s
    return out


def cagr(start: float, end: float, years: int) -> float | None:
    if years <= 0 or start <= 0 or end <= 0:
        return None
    return (end / start) ** (1 / years) - 1
