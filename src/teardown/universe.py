"""A market-wide snapshot built from SEC "frames".

A frame is one XBRL concept for one period across every filer, so the whole US market
costs one request per concept instead of one per company. Flows (revenue, costs, cash
flow) come from the annual frame of the chosen fiscal year; balances come from the most
recent quarter-end frame available, so cash and debt are as current as the filings allow.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .sec import FRAME_URL, SUBMISSIONS_URL, TICKERS_URL, fetch_json, get_json
from .statements import CONCEPTS, AnnualStatement

SHARES_CONCEPT = "WeightedAverageNumberOfDilutedSharesOutstanding"


@dataclass(frozen=True)
class Listing:
    cik: int
    ticker: str
    name: str
    exchange: str


@dataclass
class Snapshot:
    """One company: latest fiscal-year flows, latest balances, prior-year revenue, shares."""

    listing: Listing
    statement: AnnualStatement
    prior_revenue: float | None
    diluted_shares: float | None
    sic: int | None = None
    files_10k: bool = False  # foreign filers (20-F) quote prices per ADS, so they are skipped

    @property
    def growth(self) -> float | None:
        revenue = self.statement.get("revenue")
        if not self.prior_revenue or revenue is None:
            return None
        return revenue / self.prior_revenue - 1


def instant_periods(year: int) -> list[str]:
    """Quarter-end balance frames, newest first."""
    return [f"CY{year + 1}Q3I", f"CY{year + 1}Q2I", f"CY{year + 1}Q1I", f"CY{year}Q4I"]


def quarter_periods(year: int) -> list[str]:
    return [f"CY{year + 1}Q3", f"CY{year + 1}Q2", f"CY{year + 1}Q1", f"CY{year}Q4"]


def frame_values(
    cache_dir: Path, concept: str, unit: str, period: str, *, refresh: bool = False
) -> dict[int, float]:
    url = FRAME_URL.format(taxonomy="us-gaap", concept=concept, unit=unit, period=period)
    data = get_json(url, cache_dir / "frames" / f"{concept}_{period}.json", refresh=refresh)
    if not data:
        return {}
    return {int(row["cik"]): float(row["val"]) for row in data.get("data", [])}


def merge_first(sources: list[dict[int, float]]) -> dict[int, float]:
    """Union of several {cik: value} maps; earlier maps win."""
    out: dict[int, float] = {}
    for source in sources:
        for cik, value in source.items():
            out.setdefault(cik, value)
    return out


def load_listings(cache_dir: Path, exchanges: set[str], *, refresh: bool = False):
    data = get_json(TICKERS_URL, cache_dir / "company_tickers_exchange.json", refresh=refresh)
    listings: dict[int, Listing] = {}
    for cik, name, ticker, exchange in data["data"]:
        if exchange in exchanges and ticker and int(cik) not in listings:
            listings[int(cik)] = Listing(int(cik), ticker, name, exchange)
    return listings


def build_snapshots(
    cache_dir: Path, year: int, listings: dict[int, Listing], *, refresh: bool = False
) -> list[Snapshot]:
    def get(concept: str, period: str, unit: str = "USD") -> dict[int, float]:
        return frame_values(cache_dir, concept, unit, period, refresh=refresh)

    values: dict[str, dict[int, float]] = {}
    for field, (kind, concepts) in CONCEPTS.items():
        if kind == "flow":
            values[field] = merge_first([get(c, f"CY{year}") for c in concepts])
        else:  # newest period first, then concept priority
            values[field] = merge_first(
                [get(c, p) for p in instant_periods(year) for c in concepts]
            )
    revenue_concepts = CONCEPTS["revenue"][1]
    prior = merge_first([get(c, f"CY{year - 1}") for c in revenue_concepts])
    shares = merge_first(
        [get(SHARES_CONCEPT, p, "shares") for p in quarter_periods(year)]
        + [get(SHARES_CONCEPT, f"CY{year}", "shares")]
    )

    snapshots = []
    for cik in values["revenue"]:
        if cik not in listings:
            continue
        statement = AnnualStatement(year)
        for field, by_cik in values.items():
            if cik in by_cik:
                statement.values[field] = by_cik[cik]
        snapshots.append(Snapshot(listings[cik], statement, prior.get(cik), shares.get(cik)))
    return snapshots


def filer_profile(submissions: dict | None) -> dict:
    """Industry code and whether the company files US annual reports (10-K)."""
    data = submissions or {}
    sic = data.get("sic")
    forms = data.get("filings", {}).get("recent", {}).get("form", [])
    return {"sic": int(sic) if sic else None, "files_10k": "10-K" in forms}


def attach_profiles(snapshots: list[Snapshot], cache_dir: Path, *, refresh: bool = False) -> None:
    """Add industry code and filer type. Only these two facts are cached, not the filing list."""
    path = cache_dir / "filers.json"
    known: dict[str, dict] = json.loads(path.read_text()) if path.exists() else {}
    for snap in snapshots:
        key = str(snap.listing.cik)
        if key not in known or refresh:
            known[key] = filer_profile(fetch_json(SUBMISSIONS_URL.format(cik=snap.listing.cik)))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(known))
        snap.sic, snap.files_10k = known[key]["sic"], known[key]["files_10k"]
