"""Glue: one call that turns a deal into everything the reports need."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .deals import Deal, EntryValuation, entry_valuation
from .metrics import YearMetrics, cagr, compute_metrics
from .montecarlo import Assumptions, PaybackSummary, simulate_irr, simulate_payback
from .scenario import ProForma, Scenario, apply, payback_grid, required_uniform_cut
from .sec import load_company_facts
from .sensitivity import TornadoBar, elasticities, tornado
from .statements import AnnualStatement, build_statements

GRID_REVENUE_CHANGES = [-0.20, -0.10, 0.0, 0.10]
GRID_CUTS = [0.0, 0.20, 0.40, 0.60]
PAYBACK_TARGETS = [5, 7, 10]
CAGR_YEARS = 5


@dataclass
class Teardown:
    deal: Deal
    statements: list[AnnualStatement]
    metrics: list[YearMetrics]
    base: AnnualStatement
    valuation: EntryValuation
    scenarios: list[tuple[Scenario, ProForma]]
    grid: list[list[float | None]]
    required_cuts: dict[int, float | None]
    revenue_cagr: float | None
    cagr_years: int
    monte_carlo: PaybackSummary
    irrs: list[float]
    tornado: list[TornadoBar]
    elasticities: dict[str, float] | None
    assumptions: Assumptions

    @property
    def base_metrics(self) -> YearMetrics:
        return next(m for m in self.metrics if m.year == self.base.year)


SENSITIVITY_SCENARIO = 1  # the "lean operations" case in config/scenarios.toml


def run_teardown(
    deal: Deal,
    statements: list[AnnualStatement],
    scenarios: list[Scenario],
    assumptions: Assumptions | None = None,
    *,
    payback_target: float = 7.0,
) -> Teardown:
    assumptions = assumptions or Assumptions()
    by_year = {s.year: s for s in statements}
    if deal.base_year not in by_year:
        raise ValueError(f"{deal.name}: no statement for base year {deal.base_year}")
    base = by_year[deal.base_year]
    valuation = entry_valuation(deal, base)
    ev = valuation.enterprise_value

    sens = scenarios[min(SENSITIVITY_SCENARIO, len(scenarios) - 1)]
    history = [s for s in statements if base.year - CAGR_YEARS <= s.year <= base.year]
    first = history[0]
    years = base.year - first.year
    return Teardown(
        deal=deal,
        statements=statements,
        metrics=compute_metrics(statements),
        base=base,
        valuation=valuation,
        scenarios=[(sc, apply(sc, base, ev)) for sc in scenarios],
        grid=payback_grid(base, ev, GRID_REVENUE_CHANGES, GRID_CUTS),
        required_cuts={p: required_uniform_cut(base, ev, p) for p in PAYBACK_TARGETS},
        revenue_cagr=cagr(first.get("revenue"), base.get("revenue"), years),
        cagr_years=years,
        monte_carlo=simulate_payback(base, ev, assumptions, payback_target),
        irrs=simulate_irr(base, ev, base.free_cash_flow or 0.0, assumptions),
        tornado=tornado(sens, base, ev),
        elasticities=elasticities(sens, base, ev),
        assumptions=assumptions,
    )


def teardown_from_sec(
    deal: Deal,
    scenarios: list[Scenario],
    cache_dir: Path,
    assumptions: Assumptions | None = None,
    *,
    refresh: bool = False,
) -> Teardown:
    facts = load_company_facts(deal.cik, cache_dir, refresh=refresh)
    return run_teardown(deal, build_statements(facts), scenarios, assumptions)
