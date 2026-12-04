# Brightcove: acquisition teardown

Bending Spoons agreed to buy Brightcove on 2024-11-25 for $4.45 per share in cash, about $233.0M for the equity ([source](https://techcrunch.com/2024/11/25/bending-spoons-is-taking-video-platform-brightcove-private-in-233m-acquisition)). Figures below come from Brightcove's own 10-K filings (SEC XBRL data); FY2023 is the last full year reported before the deal.

## Key findings

- Revenue grew 4.1% a year over the 5 years to FY2023; growth in FY2023 was -4.7%.
- Sales & marketing was the largest cost line at 36.0% of revenue; the three opex lines together took 72.2%.
- Stock-based compensation was 6.9% of revenue: operating margin is -10.8% with it and -3.8% without it.
- The buyer paid $233.0M for the equity, got $18.6M of cash and short-term investments and took on no debt, so the business itself cost about $214.4M (1.1x revenue).
- FY2023 free cash flow was negative (-$11.1M), so the price could not be earned back without changing the business.
- With flat revenue, a 5-year payback needs an equal 50.8% cut to R&D, S&M and G&A.
- With flat revenue, a 7-year payback needs an equal 39.5% cut to R&D, S&M and G&A.
- With flat revenue, a 10-year payback needs an equal 31.1% cut to R&D, S&M and G&A.

## Financial history

|  | FY2017 | FY2018 | FY2019 | FY2020 | FY2021 | FY2022 | FY2023 (base) |
|---|---|---|---|---|---|---|---|
| Revenue | $155.9M | $164.8M | $184.5M | $197.4M | $211.1M | $211.0M | $201.2M |
| Revenue growth | 3.8% | 5.7% | 11.9% | 7.0% | 7.0% | 0.0% | -4.7% |
| Gross margin | 58.6% | 59.6% | 59.1% | 61.4% | 65.4% | 63.5% | 61.6% |
| R&D / revenue | 20.4% | 19.2% | 17.6% | 17.2% | 15.0% | 15.9% | 18.5% |
| S&M / revenue | 36.7% | 33.8% | 32.7% | 30.3% | 33.7% | 35.1% | 36.0% |
| G&A / revenue | 14.0% | 14.0% | 13.9% | 13.7% | 13.9% | 15.4% | 17.7% |
| Operating margin | -12.6% | -7.9% | -11.4% | -2.7% | 3.6% | -3.8% | -10.8% |
| SBC / revenue | 4.6% | 4.0% | 5.0% | 4.5% | 4.7% | 6.4% | 6.9% |
| Op. margin excl. SBC | -8.0% | -3.9% | -6.4% | 1.8% | 8.3% | 2.6% | -3.8% |
| Free cash flow | -$10.6M | -$2.0M | -$4.6M | $12.6M | $10.7M | $869,000 | -$11.1M |
| FCF margin | -6.8% | -1.2% | -2.5% | 6.4% | 5.1% | 0.4% | -5.5% |
| Rule of 40 (growth + FCF margin) | -3.0% | 4.5% | 9.4% | 13.4% | 12.0% | 0.4% | -10.2% |

## What the buyer paid

| Item | FY2023 |
|---|---|
| Equity value (deal price) | $233.0M |
| − Cash and short-term investments | $18.6M |
| + Cash owed to customers (held, not owned) | $0 |
| + Debt | $0 |
| = Enterprise value | $214.4M |
| EV / revenue | 1.1x |
| EV / gross profit | 1.7x |
| EV / free cash flow | n/m |
| EV / operating income excl. SBC | n/m |

## Turnaround scenarios

Illustrative assumptions applied to the base year, not Bending Spoons' actual plan. Stock-based pay is kept as a cost (a private owner pays it in cash); one-off charges are excluded; free cash flow = operating profit after 25% tax + amortisation of acquired intangibles (depreciation assumed equal to maintenance capex).

| Scenario | Revenue change | Cuts R&D / S&M / G&A | Revenue | Op. margin | FCF | EV payback |
|---|---|---|---|---|---|---|
| Status quo | 0.0% | 0.0% / 0.0% / 0.0% | $201.2M | -10.6% | -$17.7M | never |
| Lean operations | 0.0% | 25.0% / 35.0% / 35.0% | $201.2M | 12.8% | $22.9M | 9.4 yrs |
| Deep restructuring + price rise | -5.0% | 50.0% / 60.0% / 50.0% | $191.1M | 29.4% | $45.7M | 4.7 yrs |

## Sensitivity: EV payback in years

Rows change revenue; columns apply the same cut to R&D, S&M and G&A.

|  | Cut 0.0% | Cut 20.0% | Cut 40.0% | Cut 60.0% |
|---|---|---|---|---|
| Revenue -20.0% | never | never | 17.0 | 6.2 |
| Revenue -10.0% | never | never | 9.8 | 4.9 |
| Revenue 0.0% | never | 22.9 | 6.9 | 4.1 |
| Revenue 10.0% | never | 11.5 | 5.3 | 3.4 |

## Uncertainty: Monte Carlo

2,000 simulated outcomes (seed 7). Each draws a revenue change ~ Normal(-5.0%, 8.0%), a gross-margin change ~ Normal(1.0%, 2.0%) and an equal opex cut ~ Triangular(20.0%, 40.0%, 60.0%).

| Measure | Value |
|---|---|
| P(payback ≤ 7 years) | 42.2% ± 1.1% |
| Payback, 10th / 50th / 90th percentile | 4.9 yrs / 7.7 yrs / 18.1 yrs |
| IRR over 7 years, 10th / 50th / 90th percentile | -1.2% / 14.9% / 25.2% |
| P(IRR ≥ 10%) | 67.1% |

## Sensitivity of the 'Lean operations' payback

Elasticity = % change in payback for a 1% change in the input (exact derivative).

| Input | Elasticity |
|---|---|
| S&M cut | -0.83 |
| G&A cut | -0.41 |
| R&D cut | -0.30 |
| Tax rate | +0.28 |

| Input moved | Payback (down) | Payback (up) |
|---|---|---|
| S&M cut ±10 pts | 12.3 yrs | 7.6 yrs |
| Revenue change ±5 pts | 11.7 yrs | 7.8 yrs |
| Gross margin ±2 pts | 10.8 yrs | 8.3 yrs |
| R&D cut ±10 pts | 10.7 yrs | 8.3 yrs |
| G&A cut ±10 pts | 10.6 yrs | 8.4 yrs |
| Tax rate ±5 pts | 8.9 yrs | 9.9 yrs |

