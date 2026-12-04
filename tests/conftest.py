"""A small, hand-checkable company in SEC company-facts format.

FY2023: revenue 100, cost of revenue 30, R&D 20, S&M 30, G&A 10, restructuring 5
-> operating income 5, SBC 4, CFO 12, capex 2, intangible amortisation 1.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from teardown.deals import Deal


def flow(year: int, value: float, *, filed: str | None = None, form: str = "10-K") -> dict:
    return {
        "start": f"{year}-01-01",
        "end": f"{year}-12-31",
        "val": value,
        "form": form,
        "filed": filed or f"{year + 1}-02-15",
    }


def stock(year: int, value: float) -> dict:
    return {"end": f"{year}-12-31", "val": value, "form": "10-K", "filed": f"{year + 1}-02-15"}


def facts_from(concepts: dict[str, list[dict]]) -> dict:
    return {
        "cik": 1,
        "entityName": "Example Co",
        "facts": {"us-gaap": {k: {"units": {"USD": rows}} for k, rows in concepts.items()}},
    }


@pytest.fixture
def example_facts() -> dict:
    return facts_from(
        {
            "Revenues": [flow(2022, 80.0), flow(2023, 100.0)],
            "CostOfRevenue": [flow(2022, 28.0), flow(2023, 30.0)],
            "ResearchAndDevelopmentExpense": [flow(2022, 18.0), flow(2023, 20.0)],
            "SellingAndMarketingExpense": [flow(2022, 30.0), flow(2023, 30.0)],
            "GeneralAndAdministrativeExpense": [flow(2022, 10.0), flow(2023, 10.0)],
            "OperatingIncomeLoss": [flow(2022, -6.0), flow(2023, 5.0)],
            "NetIncomeLoss": [flow(2022, -7.0), flow(2023, 4.0)],
            "ShareBasedCompensation": [flow(2022, 3.0), flow(2023, 4.0)],
            "AmortizationOfIntangibleAssets": [flow(2023, 1.0)],
            "NetCashProvidedByUsedInOperatingActivities": [flow(2022, 2.0), flow(2023, 12.0)],
            "PaymentsToAcquirePropertyPlantAndEquipment": [flow(2022, 1.0), flow(2023, 2.0)],
            "CashAndCashEquivalentsAtCarryingValue": [stock(2022, 40.0), stock(2023, 50.0)],
            "ShortTermInvestments": [stock(2023, 10.0)],
            "LongTermDebt": [stock(2023, 20.0)],
        }
    )


@pytest.fixture
def example_deal() -> Deal:
    return Deal(
        key="example",
        name="Example Co",
        cik=1,
        equity_value=200.0,
        price_per_share=5.0,
        announced="2024-03-01",
        base_year=2023,
        source="https://example.com/deal",
    )


@pytest.fixture
def cache_dir(tmp_path: Path, example_facts: dict) -> Path:
    (tmp_path / "CIK0000000001.json").write_text(json.dumps(example_facts))
    return tmp_path
