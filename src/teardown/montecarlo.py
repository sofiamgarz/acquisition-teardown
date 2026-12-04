"""Monte Carlo: put uncertain assumptions in, get a distribution of outcomes out.

Each path draws a revenue change, a gross-margin change and an equal opex cut, runs the
turnaround model and records the payback (and optionally the IRR). With N independent
paths, the estimated probability p of an event has standard error sqrt(p (1 - p) / N).
Paths use a seeded generator, so every run gives the same numbers.
"""

from __future__ import annotations

import math
import random
import tomllib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from .finance import deal_cash_flows, irr
from .scenario import Scenario, apply
from .statements import AnnualStatement


@dataclass(frozen=True)
class Assumptions:
    revenue_mean: float = -0.05  # price rises and churn: revenue usually dips after a takeover
    revenue_sd: float = 0.08
    margin_mean: float = 0.01
    margin_sd: float = 0.02
    cut_low: float = 0.20  # triangular distribution for the equal opex cut
    cut_mode: float = 0.40
    cut_high: float = 0.60
    exit_multiple_low: float = 8.0  # uniform, x final-year free cash flow
    exit_multiple_high: float = 14.0
    tax_rate: float = 0.25
    paths: int = 2000
    seed: int = 7


def load_assumptions(path: Path) -> Assumptions:
    data = tomllib.loads(path.read_text())
    return Assumptions(**data.get("monte_carlo", {}))


def quantile(sorted_values: Sequence[float], q: float) -> float:
    """Linear-interpolation quantile of already sorted data (the 'type 7' definition)."""
    if not sorted_values:
        raise ValueError("no data")
    pos = (len(sorted_values) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (pos - lo)


@dataclass(frozen=True)
class Draw:
    revenue_change: float
    margin_change: float
    cut: float
    exit_multiple: float


def draws(a: Assumptions) -> list[Draw]:
    rng = random.Random(a.seed)
    out = []
    for _ in range(a.paths):
        out.append(
            Draw(
                revenue_change=max(rng.gauss(a.revenue_mean, a.revenue_sd), -0.9),
                margin_change=rng.gauss(a.margin_mean, a.margin_sd),
                cut=rng.triangular(a.cut_low, a.cut_high, a.cut_mode),
                exit_multiple=rng.uniform(a.exit_multiple_low, a.exit_multiple_high),
            )
        )
    return out


def _scenario(d: Draw, tax: float) -> Scenario:
    return Scenario("mc", d.revenue_change, d.margin_change, d.cut, d.cut, d.cut, tax)


@dataclass(frozen=True)
class PaybackSummary:
    probability: float  # P(payback <= target)
    standard_error: float
    p10: float  # math.inf means "never"
    p50: float
    p90: float
    paybacks: list[float]


def simulate_payback(
    base: AnnualStatement, ev: float, a: Assumptions, target_years: float
) -> PaybackSummary:
    paybacks = []
    for d in draws(a):
        p = apply(_scenario(d, a.tax_rate), base, ev).payback_years
        paybacks.append(math.inf if p is None else p)
    paybacks.sort()
    n = len(paybacks)
    prob = sum(p <= target_years for p in paybacks) / n
    return PaybackSummary(
        probability=prob,
        standard_error=math.sqrt(prob * (1 - prob) / n),
        p10=quantile(paybacks, 0.10),
        p50=quantile(paybacks, 0.50),
        p90=quantile(paybacks, 0.90),
        paybacks=paybacks,
    )


def simulate_irr(
    base: AnnualStatement, ev: float, start_fcf: float, a: Assumptions, *, years: int = 7
) -> list[float]:
    """IRR of each path (paths with no IRR are scored -100%), sorted."""
    out = []
    for d in draws(a):
        target = apply(_scenario(d, a.tax_rate), base, ev).free_cash_flow
        flows = deal_cash_flows(ev, start_fcf, target, years=years, exit_multiple=d.exit_multiple)
        r = irr(flows)
        out.append(-1.0 if r is None else r)
    return sorted(out)
