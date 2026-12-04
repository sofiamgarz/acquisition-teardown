"""Who could be next? Screen the market for companies that look like past deals.

Three steps, each simple on its own:
1. Filter: listed software / internet companies of the right size with high gross
   margins and little growth (all three past targets were flat or shrinking).
2. Economics: price each company at a takeover premium, then ask the turnaround model
   how likely it is to earn that price back within the target number of years
   (Monte Carlo over revenue, margin and cost-cut outcomes).
3. Resemblance: a Gaussian kernel density built on the three past deals scores how
   close each company's profile is to what this buyer has actually paid for.
Final score = resemblance x probability, so a company needs both to rank high.
"""

from __future__ import annotations

import math
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from statistics import mean, pstdev

from .analysis import Teardown
from .metrics import ratio
from .montecarlo import Assumptions, PaybackSummary, simulate_payback
from .scenario import required_uniform_cut
from .statements import AnnualStatement
from .universe import Snapshot

FEATURES = ("growth", "gross_margin", "opex_pct", "sbc_pct", "log_ev_revenue")


@dataclass(frozen=True)
class ScreenConfig:
    sic_codes: tuple[int, ...] = (2741, 4899, 7310, 7370, 7371, 7372, 7373, 7374, 7389, 8200)
    exchanges: tuple[str, ...] = ("Nasdaq", "NYSE")
    min_revenue: float = 100e6
    max_revenue: float = 5e9
    min_gross_margin: float = 0.55
    min_rnd_pct: float = 0.05
    max_growth: float = 0.10
    max_offer_equity: float = 6e9
    premium: float = 0.80  # Brightcove: ~90%, Eventbrite: ~82% over recent prices
    payback_target: float = 7.0
    bandwidth: float = 1.0  # kernel width, in standard deviations
    exclude_ciks: tuple[int, ...] = ()
    top: int = 15


def load_screen_config(path: Path) -> tuple[ScreenConfig, Assumptions]:
    data = tomllib.loads(path.read_text())
    screen = {k: tuple(v) if isinstance(v, list) else v for k, v in data.get("screen", {}).items()}
    return ScreenConfig(**screen), Assumptions(**data.get("monte_carlo", {}))


@dataclass
class Candidate:
    snapshot: Snapshot
    price: float
    price_date: str
    market_cap: float
    offer_equity: float
    enterprise_value: float
    features: dict[str, float]
    required_cut: float | None
    payback: PaybackSummary
    similarity: float = 0.0
    nearest_deal: str = ""
    z: dict[str, float] = field(default_factory=dict)

    @property
    def score(self) -> float:
        return self.similarity * self.payback.probability

    @property
    def name(self) -> str:
        return self.snapshot.listing.name

    @property
    def ticker(self) -> str:
        return self.snapshot.listing.ticker

    @property
    def revenue(self) -> float:
        return self.snapshot.statement.get("revenue")


def profile(statement: AnnualStatement, growth: float, ev: float) -> dict[str, float] | None:
    revenue = statement.get("revenue")
    gm = ratio(statement.gross_profit, revenue)
    opex = statement.recurring_opex
    sbc = statement.get("stock_compensation")
    if gm is None or opex is None or sbc is None or ev <= 0:
        return None
    return {
        "growth": growth,
        "gross_margin": gm,
        "opex_pct": opex / revenue,
        "sbc_pct": sbc / revenue,
        "log_ev_revenue": math.log(ev / revenue),
    }


def deal_profiles(teardowns: list[Teardown]) -> dict[str, dict[str, float]]:
    out = {}
    for t in teardowns:
        p = profile(t.base, t.base_metrics.revenue_growth or 0.0, t.valuation.enterprise_value)
        if p:
            out[t.deal.name] = p
    return out


def passes_filters(s: Snapshot, c: ScreenConfig) -> bool:
    st = s.statement
    revenue = st.get("revenue")
    gm = ratio(st.gross_profit, revenue)
    rnd = ratio(st.get("research_development"), revenue)
    return (
        s.sic in c.sic_codes
        and s.files_10k
        and s.listing.exchange in c.exchanges
        and s.listing.cik not in c.exclude_ciks
        and c.min_revenue <= revenue <= c.max_revenue
        and gm is not None
        and gm >= c.min_gross_margin
        and rnd is not None
        and rnd >= c.min_rnd_pct
        and s.growth is not None
        and s.growth <= c.max_growth
        and s.diluted_shares is not None
        and st.opex_lines is not None
        and st.get("stock_compensation") is not None
    )


def standardize(rows: list[dict[str, float]]) -> tuple[dict[str, float], dict[str, float]]:
    """Mean and (population) standard deviation of each feature over `rows`."""
    mu = {f: mean(r[f] for r in rows) for f in FEATURES}
    sd = {f: pstdev(r[f] for r in rows) or 1.0 for f in FEATURES}
    return mu, sd


def zscore(row: dict[str, float], mu: dict[str, float], sd: dict[str, float]) -> dict[str, float]:
    return {f: (row[f] - mu[f]) / sd[f] for f in FEATURES}


def kernel_similarity(
    z: dict[str, float], deals: dict[str, dict[str, float]], h: float
) -> tuple[float, str]:
    """Mean Gaussian kernel to the past deals, scaled so an exact match scores 1.

    K(x, d) = exp(-|x - d|^2 / (2 h^2)) is 1 at d and falls with squared distance.
    Averaging over the deals gives a kernel density estimate of the buyer's taste.
    Also returns the closest deal.
    """
    kernels = {
        name: math.exp(-sum((z[f] - d[f]) ** 2 for f in FEATURES) / (2 * h * h))
        for name, d in deals.items()
    }
    nearest = max(kernels, key=kernels.get)
    return sum(kernels.values()) / len(kernels), nearest


def screen(
    snapshots: list[Snapshot],
    quotes: dict,
    deals: dict[str, dict[str, float]],
    config: ScreenConfig,
    assumptions: Assumptions,
) -> list[Candidate]:
    candidates = []
    for s in snapshots:
        if not passes_filters(s, config) or s.listing.ticker not in quotes:
            continue
        q = quotes[s.listing.ticker]
        market_cap = q.price * s.diluted_shares
        offer = market_cap * (1 + config.premium)
        if offer > config.max_offer_equity:
            continue
        st = s.statement
        ev = offer - st.free_liquid_assets + (st.get("debt") or 0.0)
        feats = profile(st, s.growth, ev)
        if feats is None:
            continue
        candidates.append(
            Candidate(
                snapshot=s,
                price=q.price,
                price_date=q.as_of,
                market_cap=market_cap,
                offer_equity=offer,
                enterprise_value=ev,
                features=feats,
                required_cut=required_uniform_cut(st, ev, config.payback_target),
                payback=simulate_payback(st, ev, assumptions, config.payback_target),
            )
        )
    if not candidates:
        return []
    mu, sd = standardize([c.features for c in candidates] + list(deals.values()))
    deal_z = {name: zscore(p, mu, sd) for name, p in deals.items()}
    for c in candidates:
        c.z = zscore(c.features, mu, sd)
        c.similarity, c.nearest_deal = kernel_similarity(c.z, deal_z, config.bandwidth)
    return sorted(candidates, key=lambda c: c.score, reverse=True)


def prefilter(s: Snapshot, c: ScreenConfig) -> bool:
    """Cheap numeric checks first, so industry codes are only looked up for plausible names."""
    st = s.statement
    revenue = st.get("revenue")
    gm = ratio(st.gross_profit, revenue)
    rnd = ratio(st.get("research_development"), revenue)
    return (
        c.min_revenue <= revenue <= c.max_revenue
        and gm is not None
        and gm >= c.min_gross_margin
        and rnd is not None
        and rnd >= c.min_rnd_pct
    )


def run_screen(
    cache_dir: Path,
    year: int,
    deals: dict[str, dict[str, float]],
    config: ScreenConfig,
    assumptions: Assumptions,
    *,
    refresh: bool = False,
) -> list[Candidate]:
    from .market import load_quotes
    from .universe import attach_profiles, build_snapshots, load_listings

    listings = load_listings(cache_dir, set(config.exchanges), refresh=refresh)
    snapshots = [
        s
        for s in build_snapshots(cache_dir, year, listings, refresh=refresh)
        if prefilter(s, config)
    ]
    attach_profiles(snapshots, cache_dir, refresh=refresh)
    eligible = [s for s in snapshots if passes_filters(s, config)]
    quotes = load_quotes(
        [s.listing.ticker for s in eligible], cache_dir / "quotes.json", refresh=refresh
    )
    return screen(eligible, quotes, deals, config, assumptions)
