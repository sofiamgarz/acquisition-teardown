import pytest

from teardown.deals import entry_valuation
from teardown.scenario import Scenario, apply, payback_grid, required_uniform_cut
from teardown.statements import build_statements

EV = 160.0  # 200 equity - 60 cash and investments + 20 debt


@pytest.fixture
def base(example_facts):
    return build_statements(example_facts)[-1]


def test_entry_valuation(example_deal, base):
    v = entry_valuation(example_deal, base)
    assert v.enterprise_value == EV
    assert v.ev_to_revenue == 1.6
    assert v.ev_to_fcf == 16.0
    assert v.ev_to_operating_income_ex_sbc == pytest.approx(160 / 9)


def test_status_quo_keeps_sbc_as_a_cost_and_drops_one_offs(base):
    pf = apply(Scenario("status quo"), base, EV)
    assert pf.operating_profit == 10.0  # 70 gross profit - 60 opex; restructuring excluded
    # amortisation (1) is already inside the 5 of other operating items, so no add-back
    assert pf.free_cash_flow == pytest.approx(10 * 0.75)
    assert pf.payback_years == pytest.approx(EV / 7.5)


def test_cuts_revenue_and_margin_changes(base):
    sc = Scenario(
        "x",
        revenue_change=0.10,
        gross_margin_change=0.05,
        research_development_cut=0.5,
        sales_marketing_cut=0.5,
        general_admin_cut=0.5,
    )
    pf = apply(sc, base, EV)
    assert pf.revenue == pytest.approx(110.0)
    assert pf.gross_profit == pytest.approx(110 * 0.75)
    assert pf.operating_profit == pytest.approx(82.5 - 30.0)


def test_losses_are_not_taxed_and_never_pay_back(base):
    sc = Scenario("bad", revenue_change=-0.5)
    pf = apply(sc, base, EV)
    assert pf.operating_profit == pytest.approx(35.0 - 60.0)
    assert pf.free_cash_flow == pytest.approx(-25.0)
    assert pf.payback_years is None


def test_required_cut_hits_the_target_exactly(base):
    cut = required_uniform_cut(base, EV, 5)
    assert cut == pytest.approx(1 - (70 - 32 / 0.75) / 60)
    pf = apply(Scenario("check", 0, 0, cut, cut, cut), base, EV)
    assert pf.payback_years == pytest.approx(5.0)


def test_required_cut_edge_cases(base):
    assert required_uniform_cut(base, EV, 50) == 0.0  # already fast enough
    assert required_uniform_cut(base, EV, 1) is None  # impossible even with zero opex


def test_grid_improves_with_bigger_cuts(base):
    grid = payback_grid(base, EV, [0.0], [0.0, 0.3, 0.6])
    row = grid[0]
    assert row[0] > row[1] > row[2]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"sales_marketing_cut": 1.2},
        {"general_admin_cut": -0.1},
        {"revenue_change": -1.0},
        {"tax_rate": 1.0},
    ],
)
def test_invalid_scenarios_are_rejected(kwargs):
    with pytest.raises(ValueError):
        Scenario("bad", **kwargs)


def test_amortisation_inside_cost_lines_is_added_back(base):
    from dataclasses import replace

    inside = replace(base, values={**base.values, "intangible_amortization": 8.0})
    # 8 of amortisation, 5 already excluded with other operating items -> add back 3
    pf = apply(Scenario("status quo"), inside, EV)
    assert pf.free_cash_flow == pytest.approx(7.5 + 3.0)


def test_combined_sga_line_gets_the_average_cut(base):
    from dataclasses import replace

    values = {k: v for k, v in base.values.items() if k not in ("sales_marketing", "general_admin")}
    sga_only = replace(base, values={**values, "sga": 40.0})
    sc = Scenario("x", sales_marketing_cut=0.5, general_admin_cut=0.1)
    pf = apply(sc, sga_only, EV)
    assert pf.opex == {"research_development": 20.0, "sga": pytest.approx(40 * 0.7)}
