import json
from pathlib import Path

import pytest

from teardown.analysis import run_teardown
from teardown.cli import main
from teardown.report import html_report, markdown_report
from teardown.scenario import Scenario
from teardown.simulator_export import simulator_blocks
from teardown.statements import build_statements

DEALS = """
[example]
name = "Example <Co>"
cik = 1
equity_value = 200.0
price_per_share = 5.0
announced = "2024-03-01"
base_year = 2023
source = "https://example.com/deal"
"""

SCENARIOS = """
[status_quo]
name = "Status quo"

[lean]
name = "Lean"
research_development_cut = 0.3
sales_marketing_cut = 0.3
general_admin_cut = 0.3
"""


def _configs(tmp_path: Path) -> list[str]:
    (tmp_path / "deals.toml").write_text(DEALS)
    (tmp_path / "scenarios.toml").write_text(SCENARIOS)
    (tmp_path / "screen.toml").write_text("[monte_carlo]\npaths = 200\n")
    deals, scenarios = tmp_path / "deals.toml", tmp_path / "scenarios.toml"
    return [
        "--deals",
        str(deals),
        "--scenarios",
        str(scenarios),
        "--screen-config",
        str(tmp_path / "screen.toml"),
    ]


def test_report_command_writes_files_offline(tmp_path, cache_dir):
    out = tmp_path / "out"
    figs = tmp_path / "figs"
    args = ["report", "--out", str(out), "--figures", str(figs), "--no-screen"]
    code = main([*_configs(tmp_path), "--cache", str(cache_dir), *args])
    assert code == 0
    md = (out / "example.md").read_text()
    assert "| = Enterprise value | $160 |" in md
    assert "Lean" in md and "FY2023 (base)" in md
    page = (out / "index.html").read_text()
    assert "<svg" in page
    assert "Example &lt;Co&gt;" in page  # names are escaped
    assert (figs / "ev_bridge_example.svg").exists()
    assert "Monte Carlo" in md


def test_export_command_prints_valid_json(tmp_path, cache_dir, capsys):
    main([*_configs(tmp_path), "--cache", str(cache_dir), "export", "example", "--scenario", "1"])
    blocks = json.loads(capsys.readouterr().out)
    ops = blocks["operations"]
    assert ops["gross_margin_pct"] == 0.70
    assert ops["initial_opex_pct_rev"] == 0.60
    assert ops["target_opex_pct_rev"] == 0.42
    assert blocks["debt"]["purchase_ev"] == 160.0


def test_simulator_values_stay_in_simulator_ranges(example_facts, example_deal):
    t = run_teardown(
        example_deal,
        build_statements(example_facts),
        [Scenario("all gone", 0, 0, 1.0, 1.0, 1.0)],
    )
    ops = simulator_blocks(t)["operations"]
    assert ops["target_opex_pct_rev"] == 0.05  # clipped to the simulator minimum


def test_markdown_findings_mention_the_key_numbers(example_facts, example_deal):
    t = run_teardown(example_deal, build_statements(example_facts), [Scenario("Status quo")])
    md = markdown_report(t)
    assert "about $160 (1.6x revenue)" in md
    assert "took on $20 of debt" in md
    assert html_report([t]).startswith("<!doctype html>")


def test_missing_config_gives_a_clear_error(tmp_path):
    with pytest.raises(SystemExit, match="config file not found"):
        main(["--deals", str(tmp_path / "nope.toml"), "report"])


def test_negative_zero_percent_is_shown_as_zero():
    from teardown.report import pct

    assert pct(-0.0001) == "0.0%"
    assert pct(-0.012) == "-1.2%"
