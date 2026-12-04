"""Command line.

teardown report             deal reports, market screen, figures and the HTML dashboard
teardown show <company>     one deal report in the terminal
teardown screen             the market screen only
teardown export <company>   inputs for saas-ma-leverage-simulator
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .analysis import teardown_from_sec
from .deals import load_deals
from .figures import build_figures, write_figures
from .report import html_report, markdown_report, screen_csv, screen_markdown
from .scenario import load_scenarios
from .screen import deal_profiles, load_screen_config, run_screen
from .simulator_export import simulator_blocks

ROOT = Path.cwd()  # run from the project folder (or /app in Docker)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="teardown", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--deals", type=Path, default=ROOT / "config" / "deals.toml")
    p.add_argument("--scenarios", type=Path, default=ROOT / "config" / "scenarios.toml")
    p.add_argument("--screen-config", type=Path, default=ROOT / "config" / "screen.toml")
    p.add_argument("--cache", type=Path, default=ROOT / "data" / "cache")
    p.add_argument("--refresh", action="store_true", help="download fresh SEC data and prices")
    sub = p.add_subparsers(dest="command", required=True)

    rep = sub.add_parser("report", help="write every report, figure and the dashboard")
    rep.add_argument("--out", type=Path, default=ROOT / "reports")
    rep.add_argument("--figures", type=Path, default=ROOT / "docs" / "figures")
    rep.add_argument("--no-screen", action="store_true", help="skip the market screen")
    rep.add_argument("--year", type=int, default=2025, help="fiscal year for the screen")

    show = sub.add_parser("show", help="print one company's Markdown report")
    show.add_argument("company")

    scr = sub.add_parser("screen", help="print the market screen")
    scr.add_argument("--year", type=int, default=2025)

    exp = sub.add_parser("export", help="print saas-ma-leverage-simulator input blocks")
    exp.add_argument("company")
    exp.add_argument("--scenario", type=int, default=0, help="scenario index for target opex")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    for path in (args.deals, args.scenarios):
        if not path.exists():
            sys.exit(f"config file not found: {path} (run from the project folder or pass it)")
    deals = load_deals(args.deals)
    scenarios = list(load_scenarios(args.scenarios).values())
    if args.screen_config.exists():
        screen_cfg, assumptions = load_screen_config(args.screen_config)
    else:
        from .montecarlo import Assumptions
        from .screen import ScreenConfig

        screen_cfg, assumptions = ScreenConfig(), Assumptions()

    def teardown(key: str):
        if key not in deals:
            sys.exit(f"unknown company {key!r}; choose from {', '.join(deals)}")
        return teardown_from_sec(
            deals[key], scenarios, args.cache, assumptions, refresh=args.refresh
        )

    if args.command == "show":
        print(markdown_report(teardown(args.company)))
        return 0
    if args.command == "export":
        print(json.dumps(simulator_blocks(teardown(args.company), args.scenario), indent=2))
        return 0

    results = [teardown(key) for key in deals]
    cands = []
    if args.command == "screen" or not args.no_screen:
        cands = run_screen(
            args.cache,
            args.year,
            deal_profiles(results),
            screen_cfg,
            assumptions,
            refresh=args.refresh,
        )
    if args.command == "screen":
        print(screen_markdown(cands, screen_cfg, assumptions))
        return 0

    args.out.mkdir(parents=True, exist_ok=True)
    for key, t in zip(deals, results, strict=True):
        (args.out / f"{key}.md").write_text(markdown_report(t) + "\n")
    figs = build_figures(results, cands, screen_cfg.top)
    write_figures(figs, args.figures)
    if cands:
        (args.out / "screen.md").write_text(screen_markdown(cands, screen_cfg, assumptions))
        (args.out / "screen.csv").write_text(screen_csv(cands))
    (args.out / "index.html").write_text(html_report(results, figs, cands, screen_cfg.top))
    screened = f"a screen of {len(cands)} companies, " if cands else ""
    print(f"wrote {len(results)} deal reports, {screened}{len(figs)} figures and index.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
