"""Turn raw XBRL facts into clean annual statements.

Companies tag the same line item with different concepts (and sometimes switch
concepts between years), so each field lists fallbacks in priority order.
For every fiscal year we keep the value from the most recent 10-K, which picks up
restatements and reclassifications.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

# field -> (kind, concepts in priority order)
# "flow" items cover a period (income statement, cash flow); "stock" items are
# point-in-time balances.
CONCEPTS: dict[str, tuple[str, tuple[str, ...]]] = {
    "revenue": (
        "flow",
        (
            "Revenues",
            "RevenueFromContractWithCustomerExcludingAssessedTax",
            "RevenueFromContractWithCustomerIncludingAssessedTax",
        ),
    ),
    "cost_of_revenue": ("flow", ("CostOfRevenue", "CostOfGoodsAndServicesSold")),
    "gross_profit": ("flow", ("GrossProfit",)),
    "research_development": ("flow", ("ResearchAndDevelopmentExpense",)),
    "sales_marketing": ("flow", ("SellingAndMarketingExpense",)),
    "general_admin": ("flow", ("GeneralAndAdministrativeExpense",)),
    # Some companies report one combined "selling, general and administrative" line.
    "sga": ("flow", ("SellingGeneralAndAdministrativeExpense",)),
    "operating_income": ("flow", ("OperatingIncomeLoss",)),
    "net_income": ("flow", ("NetIncomeLoss",)),
    "stock_compensation": (
        "flow",
        ("ShareBasedCompensation", "AllocatedShareBasedCompensationExpense"),
    ),
    "intangible_amortization": ("flow", ("AmortizationOfIntangibleAssets",)),
    "operating_cash_flow": ("flow", ("NetCashProvidedByUsedInOperatingActivities",)),
    "capex": ("flow", ("PaymentsToAcquirePropertyPlantAndEquipment",)),
    "capitalized_software": ("flow", ("PaymentsToDevelopSoftware",)),
    "cash": ("stock", ("CashAndCashEquivalentsAtCarryingValue",)),
    "short_term_investments": (
        "stock",
        (
            "ShortTermInvestments",
            "MarketableSecuritiesCurrent",
            "AvailableForSaleSecuritiesDebtSecuritiesCurrent",
        ),
    ),
    # Money collected on behalf of customers (e.g. ticket sales owed to event creators).
    # It sits in cash but belongs to someone else.
    "customer_funds_owed": (
        "stock",
        ("AccountsPayableUnderwritersPromotersAndEmployeesOtherThanSalariesAndWagesCurrent",),
    ),
    "debt": (
        "stock",
        (
            "LongTermDebt",
            "LongTermDebtNoncurrent",
            "ConvertibleDebtNoncurrent",
            "ConvertibleNotesPayable",
            "SeniorNotes",
        ),
    ),
    "deferred_revenue": (
        "stock",
        ("DeferredRevenueCurrent", "ContractWithCustomerLiabilityCurrent"),
    ),
}

ANNUAL_FORMS = {"10-K", "10-K/A"}
MIN_YEAR_DAYS, MAX_YEAR_DAYS = 350, 380


@dataclass
class AnnualStatement:
    year: int
    values: dict[str, float] = field(default_factory=dict)

    def get(self, name: str) -> float | None:
        return self.values.get(name)

    @property
    def gross_profit(self) -> float | None:
        reported = self.get("gross_profit")
        if reported is not None:
            return reported
        revenue, cost = self.get("revenue"), self.get("cost_of_revenue")
        return None if revenue is None or cost is None else revenue - cost

    @property
    def opex_lines(self) -> dict[str, float] | None:
        """The cost lines an acquirer can reshape: R&D plus either S&M and G&A, or SG&A."""
        rnd = self.get("research_development")
        sm, ga, sga = self.get("sales_marketing"), self.get("general_admin"), self.get("sga")
        if rnd is None:
            return None
        if sm is not None and ga is not None:
            return {"research_development": rnd, "sales_marketing": sm, "general_admin": ga}
        if sga is not None:
            return {"research_development": rnd, "sga": sga}
        return None

    @property
    def recurring_opex(self) -> float | None:
        lines = self.opex_lines
        return None if lines is None else sum(lines.values())

    @property
    def other_operating_items(self) -> float | None:
        """Restructuring, impairments and other items between opex and operating income."""
        gp, opex, op_income = self.gross_profit, self.recurring_opex, self.get("operating_income")
        if gp is None or opex is None or op_income is None:
            return None
        return gp - opex - op_income

    @property
    def free_cash_flow(self) -> float | None:
        cfo = self.get("operating_cash_flow")
        if cfo is None:
            return None
        return cfo - (self.get("capex") or 0.0) - (self.get("capitalized_software") or 0.0)

    @property
    def total_investments(self) -> float:
        return (self.get("capex") or 0.0) + (self.get("capitalized_software") or 0.0)

    @property
    def liquid_assets(self) -> float:
        return (self.get("cash") or 0.0) + (self.get("short_term_investments") or 0.0)

    @property
    def free_liquid_assets(self) -> float:
        """Cash the owner can actually use: liquid assets minus funds owed to customers."""
        return self.liquid_assets - (self.get("customer_funds_owed") or 0.0)


def _days(start: str, end: str) -> int:
    return (date.fromisoformat(end) - date.fromisoformat(start)).days


def annual_values(facts: dict, concept: str, kind: str) -> dict[int, float]:
    """Fiscal-year -> value for one us-gaap concept, keeping the latest 10-K filing."""
    node = facts.get("facts", {}).get("us-gaap", {}).get(concept)
    if node is None:
        return {}
    rows = node.get("units", {}).get("USD", [])
    best: dict[int, tuple[str, float]] = {}
    for row in rows:
        if row.get("form") not in ANNUAL_FORMS:
            continue
        if kind == "flow":
            if "start" not in row:
                continue
            if not MIN_YEAR_DAYS <= _days(row["start"], row["end"]) <= MAX_YEAR_DAYS:
                continue
        elif "start" in row:
            continue
        year = int(row["end"][:4])
        filed = row.get("filed", "")
        if year not in best or filed > best[year][0]:
            best[year] = (filed, float(row["val"]))
    return {year: value for year, (_, value) in best.items()}


def build_statements(facts: dict) -> list[AnnualStatement]:
    """One statement per fiscal year that reports revenue, oldest first."""
    by_year: dict[int, AnnualStatement] = {}
    for name, (kind, concepts) in CONCEPTS.items():
        merged: dict[int, float] = {}
        for concept in concepts:  # earlier concepts win for years they cover
            for year, value in annual_values(facts, concept, kind).items():
                merged.setdefault(year, value)
        for year, value in merged.items():
            by_year.setdefault(year, AnnualStatement(year)).values[name] = value
    return [s for _, s in sorted(by_year.items()) if s.get("revenue") is not None]
