from conftest import facts_from, flow, stock

from teardown.metrics import cagr, compute_metrics
from teardown.statements import annual_values, build_statements


def test_latest_10k_wins_for_restated_years():
    facts = facts_from(
        {"Revenues": [flow(2022, 90.0, filed="2023-02-01"), flow(2022, 95.0, filed="2024-02-01")]}
    )
    assert annual_values(facts, "Revenues", "flow") == {2022: 95.0}


def test_quarters_and_10q_filings_are_ignored():
    quarter = {
        "start": "2023-10-01",
        "end": "2023-12-31",
        "val": 30.0,
        "form": "10-K",
        "filed": "2024-02-01",
    }
    facts = facts_from({"Revenues": [quarter, flow(2023, 99.0, form="10-Q"), flow(2023, 100.0)]})
    assert annual_values(facts, "Revenues", "flow") == {2023: 100.0}


def test_stock_items_skip_period_rows():
    facts = facts_from({"LongTermDebt": [stock(2023, 20.0), flow(2023, 999.0)]})
    assert annual_values(facts, "LongTermDebt", "stock") == {2023: 20.0}


def test_concept_fallbacks_fill_gaps_without_overriding():
    facts = facts_from(
        {
            "Revenues": [flow(2021, 10.0), flow(2022, 20.0)],
            "RevenueFromContractWithCustomerExcludingAssessedTax": [
                flow(2022, 21.0),
                flow(2023, 30.0),
            ],
        }
    )
    revenue = {s.year: s.get("revenue") for s in build_statements(facts)}
    assert revenue == {2021: 10.0, 2022: 20.0, 2023: 30.0}


def test_derived_lines(example_facts):
    s = build_statements(example_facts)[-1]
    assert s.year == 2023
    assert s.gross_profit == 70.0  # derived: revenue - cost of revenue
    assert s.recurring_opex == 60.0
    assert s.other_operating_items == 5.0  # the restructuring charge
    assert s.free_cash_flow == 10.0
    assert s.liquid_assets == 60.0
    assert s.free_liquid_assets == 60.0


def test_customer_funds_reduce_usable_cash():
    facts = facts_from(
        {
            "Revenues": [flow(2023, 100.0)],
            "CashAndCashEquivalentsAtCarryingValue": [stock(2023, 50.0)],
            "AccountsPayableUnderwritersPromotersAndEmployeesOtherThanSalariesAndWagesCurrent": [
                stock(2023, 35.0)
            ],
        }
    )
    assert build_statements(facts)[0].free_liquid_assets == 15.0


def test_metrics(example_facts):
    m = compute_metrics(build_statements(example_facts))[-1]
    assert m.revenue_growth == 0.25
    assert m.gross_margin == 0.70
    assert m.sales_marketing_pct == 0.30
    assert m.operating_margin == 0.05
    assert m.operating_margin_ex_sbc == 0.09
    assert m.fcf_margin == 0.10
    assert m.rule_of_40 == 0.35


def test_growth_is_blank_after_a_missing_year():
    facts = facts_from({"Revenues": [flow(2020, 50.0), flow(2022, 80.0)]})
    assert compute_metrics(build_statements(facts))[-1].revenue_growth is None


def test_cagr():
    assert abs(cagr(100.0, 121.0, 2) - 0.10) < 1e-12
    assert cagr(0.0, 50.0, 3) is None
