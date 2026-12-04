import json
import math
import xml.etree.ElementTree as ET

import pytest

from teardown import charts
from teardown.market import Quote, parse_chart
from teardown.montecarlo import Assumptions
from teardown.screen import (
    FEATURES,
    ScreenConfig,
    kernel_similarity,
    passes_filters,
    profile,
    screen,
    standardize,
    zscore,
)
from teardown.statements import AnnualStatement
from teardown.universe import Listing, Snapshot, filer_profile, frame_values, merge_first


def make_snapshot(cik=1, ticker="EXM", revenue=200e6, prior=205e6, sic=7372, shares=10e6):
    st = AnnualStatement(
        2025,
        {
            "revenue": revenue,
            "gross_profit": 0.75 * revenue,
            "research_development": 0.25 * revenue,
            "sales_marketing": 0.30 * revenue,
            "general_admin": 0.15 * revenue,
            "operating_income": 0.05 * revenue,
            "stock_compensation": 0.08 * revenue,
            "cash": 30e6,
            "debt": 10e6,
        },
    )
    snap = Snapshot(Listing(cik, ticker, f"Example {ticker}", "Nasdaq"), st, prior, shares)
    snap.sic, snap.files_10k = sic, True
    return snap


DEAL = {
    "Example deal": {
        "growth": -0.02,
        "gross_margin": 0.75,
        "opex_pct": 0.7,
        "sbc_pct": 0.08,
        "log_ev_revenue": math.log(1.5),
    }
}


# ---- universe ----


def test_frame_values_reads_cached_frame(tmp_path):
    (tmp_path / "frames").mkdir()
    rows = {"data": [{"cik": 5, "val": 100}, {"cik": 6, "val": 7.5}]}
    (tmp_path / "frames" / "Revenues_CY2025.json").write_text(json.dumps(rows))
    assert frame_values(tmp_path, "Revenues", "USD", "CY2025") == {5: 100.0, 6: 7.5}


def test_merge_first_keeps_priority():
    assert merge_first([{1: 1.0}, {1: 2.0, 2: 3.0}]) == {1: 1.0, 2: 3.0}


def test_filer_profile():
    sub = {"sic": "7372", "filings": {"recent": {"form": ["10-Q", "10-K", "8-K"]}}}
    assert filer_profile(sub) == {"sic": 7372, "files_10k": True}
    assert filer_profile({"sic": "", "filings": {"recent": {"form": ["20-F"]}}}) == {
        "sic": None,
        "files_10k": False,
    }


def test_parse_chart():
    payload = {
        "chart": {
            "result": [{"meta": {"regularMarketPrice": 12.5, "regularMarketTime": 1796331600}}]
        }
    }
    q = parse_chart("ABC", payload)
    assert q.price == 12.5 and q.as_of == "2026-12-03"
    assert parse_chart("ABC", {"chart": {"result": None}}) is None


# ---- screen ----


def test_filters():
    cfg = ScreenConfig()
    assert passes_filters(make_snapshot(), cfg)
    assert not passes_filters(make_snapshot(sic=2834), cfg)  # pharma
    assert not passes_filters(make_snapshot(prior=100e6), cfg)  # growing 100%
    assert not passes_filters(make_snapshot(revenue=50e6, prior=50e6), cfg)  # too small
    foreign = make_snapshot()
    foreign.files_10k = False
    assert not passes_filters(foreign, cfg)


def test_kernel_similarity_is_one_at_a_deal_and_falls_with_distance():
    z = {f: 0.0 for f in FEATURES}
    deals = {"A": dict(z)}
    assert kernel_similarity(z, deals, 1.0) == (1.0, "A")
    far = {**z, "growth": 2.0}
    near = {**z, "growth": 1.0}
    assert kernel_similarity(far, deals, 1.0)[0] < kernel_similarity(near, deals, 1.0)[0]
    assert kernel_similarity(near, deals, 1.0)[0] == pytest.approx(math.exp(-0.5))


def test_standardize_gives_zero_mean():
    rows = [{f: float(i) for f in FEATURES} for i in range(5)]
    mu, sd = standardize(rows)
    zs = [zscore(r, mu, sd) for r in rows]
    assert sum(z["growth"] for z in zs) == pytest.approx(0.0)


def test_screen_prices_at_a_premium_and_ranks():
    snaps = [make_snapshot(1, "AAA", shares=10e6), make_snapshot(2, "BBB", shares=40e6)]
    quotes = {"AAA": Quote("AAA", 10.0, "2026-12-03"), "BBB": Quote("BBB", 10.0, "2026-12-03")}
    cfg = ScreenConfig(premium=0.5)
    res = screen(snaps, quotes, DEAL, cfg, Assumptions(paths=200))
    by = {c.ticker: c for c in res}
    assert by["AAA"].market_cap == 100e6
    assert by["AAA"].enterprise_value == pytest.approx(150e6 - 30e6 + 10e6)
    assert by["AAA"].payback.probability >= by["BBB"].payback.probability  # cheaper
    assert [c.score for c in res] == sorted((c.score for c in res), reverse=True)


def test_screen_skips_companies_without_a_quote():
    res = screen([make_snapshot()], {}, DEAL, ScreenConfig(), Assumptions(paths=50))
    assert res == []


def test_profile_needs_positive_ev():
    assert profile(make_snapshot().statement, 0.0, -1.0) is None


# ---- charts ----


@pytest.mark.parametrize("lo, hi", [(0, 1), (-0.13, 0.42), (3, 3870), (-250e6, 1.4e9)])
def test_nice_ticks_cover_the_range_with_round_steps(lo, hi):
    ticks = charts.nice_ticks(lo, hi)
    assert ticks[0] <= lo and ticks[-1] >= hi
    step = ticks[1] - ticks[0]
    mantissa = step / 10 ** math.floor(math.log10(step))
    assert round(mantissa, 6) in (1, 2, 5, 10)
    assert 3 <= len(ticks) <= 12


def test_scale_maps_endpoints():
    s = charts.Scale(0, 10, 100, 200)
    assert s(0) == 100 and s(10) == 200 and s(5) == 150


def test_charts_are_valid_xml_and_escape_text():
    svgs = [
        charts.grouped_bars("A <b>", ["x", "y"], [("s&p", [1.0, -2.0], charts.BLUE)], str),
        charts.waterfall("W", [("a", 5, "total"), ("b", -2, "delta"), ("c", 3, "total")], str),
        charts.heatmap("H", ["r"], ["c1", "c2"], [[1.0, None]], str, good=0, bad=2),
        charts.histogram("Hi", [("s", [0.1, 0.5, 0.9], charts.RED)], lo=0, hi=1, bins=4, fmt=str),
        charts.tornado("T", [("x", 1.0, 3.0), ("y", None, 2.5)], 2.0, str),
        charts.scatter(
            "S",
            [
                {"x": 0, "y": 1, "r": 4, "color": "#000000", "label": "<L>"},
                {"x": 1, "y": 2, "r": 4, "color": "#000000"},
            ],
            x_label="x",
            y_label="y",
            x_fmt=str,
            y_fmt=str,
        ),
        charts.hbars("B", [("a", 1.0, charts.BLUE, "note")], str),
        charts.lines("L", [1, 2], [("s", [(1, 1.0), (2, 2.0)], charts.BLUE)], str),
        charts.stacked_cost_bars("C", [("r", [("cost", 0.5, charts.GREY)], 0.5)]),
    ]
    for svg in svgs:
        root = ET.fromstring(svg)
        assert root.tag.endswith("svg")
    assert "A &lt;b&gt;" in svgs[0] and "&lt;L&gt;" in svgs[5]


def test_diverging_colour_endpoints():
    assert charts.diverging(0.0) == "#2f9e44"
    assert charts.diverging(1.0) == "#c92a2a"
