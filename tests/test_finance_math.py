import math
import random

import pytest

from teardown.finance import deal_cash_flows, irr, moic, npv, sign_changes
from teardown.montecarlo import Assumptions, draws, quantile, simulate_payback
from teardown.scenario import Scenario, apply
from teardown.sensitivity import elasticities, payback_gradient, tornado
from teardown.statements import build_statements

EV = 160.0


@pytest.fixture
def base(example_facts):
    return build_statements(example_facts)[-1]


# ---- time value of money ----


def test_npv_discounts_each_year():
    assert npv(0.10, [-100, 110]) == pytest.approx(0.0)
    assert npv(0.0, [-100, 30, 30, 30]) == pytest.approx(-10.0)


@pytest.mark.parametrize(
    "flows, expected",
    [([-100, 110], 0.10), ([-100, 0, 121], 0.10), ([-100, 50, 50, 50], 0.2337519)],
)
def test_irr_known_values(flows, expected):
    assert irr(flows) == pytest.approx(expected, abs=1e-6)


def test_irr_is_a_root_of_npv_for_random_conventional_flows():
    rng = random.Random(1)
    for _ in range(200):
        flows = [-rng.uniform(50, 500)] + [rng.uniform(0, 200) for _ in range(rng.randint(1, 10))]
        r = irr(flows)
        if r is not None:
            assert abs(npv(r, flows)) < 1e-6 * sum(abs(f) for f in flows)
            assert sign_changes(flows) == 1


def test_irr_none_when_money_never_comes_back():
    assert irr([-100, -10, -10]) is None


def test_moic():
    assert moic([-100, 50, 100]) == 1.5
    assert moic([10, 20]) is None


def test_deal_cash_flows_ramp_and_exit():
    flows = deal_cash_flows(100, 0, 10, years=3, ramp_years=2, exit_multiple=10)
    assert flows == [-100, 5, 10, 10 + 100]
    loss = deal_cash_flows(100, -5, -5, years=2, exit_multiple=10)
    assert loss[-1] == -5  # no exit value for a loss-making business


# ---- sensitivity ----


def test_gradient_matches_finite_differences(base):
    sc = Scenario("lean", 0.02, 0.01, 0.3, 0.4, 0.2, 0.25)
    grad = payback_gradient(sc, base, EV)
    h = 1e-6
    for name in ["revenue_change", "gross_margin_change", "sales_marketing_cut", "tax_rate"]:
        up = apply(Scenario(**{**sc.__dict__, name: getattr(sc, name) + h}), base, EV)
        down = apply(Scenario(**{**sc.__dict__, name: getattr(sc, name) - h}), base, EV)
        numeric = (up.payback_years - down.payback_years) / (2 * h)
        assert grad[name] == pytest.approx(numeric, rel=1e-4)


def test_elasticities_have_expected_signs(base):
    e = elasticities(Scenario("lean", 0.02, 0.01, 0.3, 0.4, 0.2, 0.25), base, EV)
    assert e["sales_marketing_cut"] < 0  # cutting more shortens the payback
    assert e["tax_rate"] > 0


def test_no_gradient_without_a_payback(base):
    assert payback_gradient(Scenario("bad", -0.5), base, EV) is None


def test_tornado_is_sorted_widest_first(base):
    bars = tornado(Scenario("lean", 0, 0, 0.3, 0.3, 0.3), base, EV)
    widths = [abs(b.low - b.high) for b in bars]
    assert widths == sorted(widths, reverse=True)


# ---- Monte Carlo ----


def test_quantile_interpolates():
    data = [1.0, 2.0, 3.0, 4.0]
    assert quantile(data, 0.0) == 1.0
    assert quantile(data, 1.0) == 4.0
    assert quantile(data, 0.5) == 2.5


def test_draws_are_reproducible_and_in_range():
    a = Assumptions(paths=500, seed=3)
    first, second = draws(a), draws(a)
    assert first == second
    assert all(a.cut_low <= d.cut <= a.cut_high for d in first)
    assert all(d.revenue_change >= -0.9 for d in first)
    assert draws(Assumptions(paths=500, seed=4)) != first


def test_probability_and_standard_error(base):
    s = simulate_payback(base, EV, Assumptions(paths=400), 7)
    assert 0.0 <= s.probability <= 1.0
    assert s.standard_error == pytest.approx(math.sqrt(s.probability * (1 - s.probability) / 400))
    assert s.p10 <= s.p50 <= s.p90


def test_cheaper_price_means_higher_probability(base):
    a = Assumptions(paths=400)
    assert (
        simulate_payback(base, 50, a, 7).probability
        >= simulate_payback(base, 300, a, 7).probability
    )
