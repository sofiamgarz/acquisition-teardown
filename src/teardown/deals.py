"""Deal terms and the entry valuation they imply."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

from .metrics import ratio
from .statements import AnnualStatement


@dataclass(frozen=True)
class Deal:
    key: str
    name: str
    cik: int
    equity_value: float
    price_per_share: float
    announced: str
    base_year: int  # last full fiscal year reported before the announcement
    source: str
    notes: str = ""


def load_deals(path: Path) -> dict[str, Deal]:
    data = tomllib.loads(path.read_text())
    return {key: Deal(key=key, **fields) for key, fields in data.items()}


@dataclass(frozen=True)
class EntryValuation:
    equity_value: float
    liquid_assets: float
    customer_funds_owed: float
    debt: float
    enterprise_value: float
    ev_to_revenue: float | None
    ev_to_gross_profit: float | None
    ev_to_fcf: float | None
    ev_to_operating_income_ex_sbc: float | None


def entry_valuation(deal: Deal, base: AnnualStatement) -> EntryValuation:
    """Enterprise value = equity price - cash the buyer can use + debt it takes on.

    Cash collected for customers (and owed back to them) is not usable, so it is excluded.
    """
    debt = base.get("debt") or 0.0
    ev = deal.equity_value - base.free_liquid_assets + debt
    op, sbc = base.get("operating_income"), base.get("stock_compensation")
    op_ex_sbc = None if op is None or sbc is None else op + sbc
    return EntryValuation(
        equity_value=deal.equity_value,
        liquid_assets=base.liquid_assets,
        customer_funds_owed=base.get("customer_funds_owed") or 0.0,
        debt=debt,
        enterprise_value=ev,
        ev_to_revenue=ratio(ev, base.get("revenue")),
        ev_to_gross_profit=ratio(ev, base.gross_profit),
        ev_to_fcf=ratio(ev, base.free_cash_flow),
        ev_to_operating_income_ex_sbc=ratio(ev, op_ex_sbc),
    )
