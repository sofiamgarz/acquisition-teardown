# Vimeo: acquisition teardown

Bending Spoons agreed to buy Vimeo on 2025-09-10 for $7.85 per share in cash, about $1.38B for the equity ([source](https://www.globenewswire.com/news-release/2025/09/10/3147770/0/en/vimeo-enters-into-definitive-agreement-to-be-acquired-by-bending-spoons-for-1-38-billion.html)). Figures below come from Vimeo's own 10-K filings (SEC XBRL data); FY2024 is the last full year reported before the deal.

## Key findings

- Revenue grew 16.3% a year over the 5 years to FY2024; growth in FY2024 was 0.0%.
- Sales & marketing was the largest cost line at 28.7% of revenue; the three opex lines together took 73.3%.
- Stock-based compensation was 7.8% of revenue: operating margin is 4.5% with it and 12.3% without it.
- The buyer paid $1.38B for the equity, got $325.3M of cash and short-term investments and took on no debt, so the business itself cost about $1.05B (2.5x revenue).
- At the FY2024 free cash flow of $56.6M, the price would take 18.6 yrs to earn back (5.4% a year).
- With flat revenue, a 5-year payback needs an equal 85.3% cut to R&D, S&M and G&A.
- With flat revenue, a 7-year payback needs an equal 59.0% cut to R&D, S&M and G&A.
- With flat revenue, a 10-year payback needs an equal 39.3% cut to R&D, S&M and G&A.

## Financial history

|  | FY2019 | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 (base) |
|---|---|---|---|---|---|---|
| Revenue | $196.0M | $283.2M | $391.7M | $433.0M | $417.2M | $417.0M |
| Revenue growth | — | 44.5% | 38.3% | 10.6% | -3.7% | 0.0% |
| Gross margin | 60.4% | 68.5% | 73.8% | 76.1% | 78.1% | 78.2% |
| R&D / revenue | 24.0% | 22.7% | 27.0% | 29.5% | 25.7% | 26.2% |
| S&M / revenue | 44.6% | 37.3% | 39.0% | 39.4% | 36.3% | 28.7% |
| G&A / revenue | 17.4% | 17.6% | 21.7% | 24.7% | 11.8% | 18.4% |
| Operating margin | -30.7% | -14.4% | -15.6% | -19.2% | 3.1% | 4.5% |
| SBC / revenue | 2.7% | 4.1% | 11.5% | 14.9% | 2.9% | 7.8% |
| Op. margin excl. SBC | -28.0% | -10.3% | -4.1% | -4.3% | 6.0% | 12.3% |
| Free cash flow | -$30.0M | $13.0M | $15.5M | -$37.9M | $37.7M | $56.6M |
| FCF margin | -15.3% | 4.6% | 4.0% | -8.7% | 9.0% | 13.6% |
| Rule of 40 (growth + FCF margin) | — | 49.1% | 42.3% | 1.8% | 5.4% | 13.5% |

## What the buyer paid

| Item | FY2024 |
|---|---|
| Equity value (deal price) | $1.38B |
| − Cash and short-term investments | $325.3M |
| + Cash owed to customers (held, not owned) | $0 |
| + Debt | $0 |
| = Enterprise value | $1.05B |
| EV / revenue | 2.5x |
| EV / gross profit | 3.2x |
| EV / free cash flow | 18.6x |
| EV / operating income excl. SBC | 20.5x |

## Turnaround scenarios

Illustrative assumptions applied to the base year, not Bending Spoons' actual plan. Stock-based pay is kept as a cost (a private owner pays it in cash); one-off charges are excluded; free cash flow = operating profit after 25% tax + amortisation of acquired intangibles (depreciation assumed equal to maintenance capex).

| Scenario | Revenue change | Cuts R&D / S&M / G&A | Revenue | Op. margin | FCF | EV payback |
|---|---|---|---|---|---|---|
| Status quo | 0.0% | 0.0% / 0.0% / 0.0% | $417.0M | 4.9% | $15.3M | 68.8 yrs |
| Lean operations | 0.0% | 25.0% / 35.0% / 35.0% | $417.0M | 27.9% | $87.4M | 12.1 yrs |
| Deep restructuring + price rise | -5.0% | 50.0% / 60.0% / 50.0% | $396.2M | 44.7% | $132.7M | 7.9 yrs |

## Sensitivity: EV payback in years

Rows change revenue; columns apply the same cut to R&D, S&M and G&A.

|  | Cut 0.0% | Cut 20.0% | Cut 40.0% | Cut 60.0% |
|---|---|---|---|---|
| Revenue -20.0% | never | 86.0 | 18.1 | 10.1 |
| Revenue -10.0% | never | 28.7 | 12.8 | 8.2 |
| Revenue 0.0% | 68.8 | 17.2 | 9.9 | 6.9 |
| Revenue 10.0% | 26.5 | 12.3 | 8.0 | 5.9 |

## Uncertainty: Monte Carlo

2,000 simulated outcomes (seed 7). Each draws a revenue change ~ Normal(-5.0%, 8.0%), a gross-margin change ~ Normal(1.0%, 2.0%) and an equal opex cut ~ Triangular(20.0%, 40.0%, 60.0%).

| Measure | Value |
|---|---|
| P(payback ≤ 7 years) | 2.4% ± 0.3% |
| Payback, 10th / 50th / 90th percentile | 7.9 yrs / 10.8 yrs / 17.5 yrs |
| IRR over 7 years, 10th / 50th / 90th percentile | 0.2% / 9.1% / 15.5% |
| P(IRR ≥ 10%) | 44.1% |

## Sensitivity of the 'Lean operations' payback

Elasticity = % change in payback for a 1% change in the input (exact derivative).

| Input | Elasticity |
|---|---|
| S&M cut | -0.36 |
| Tax rate | +0.33 |
| R&D cut | -0.23 |
| G&A cut | -0.23 |

| Input moved | Payback (down) | Payback (up) |
|---|---|---|
| Revenue change ±5 pts | 14.0 yrs | 10.6 yrs |
| S&M cut ±10 pts | 13.5 yrs | 10.9 yrs |
| R&D cut ±10 pts | 13.3 yrs | 11.0 yrs |
| Gross margin ±2 pts | 13.0 yrs | 11.3 yrs |
| Tax rate ±5 pts | 11.3 yrs | 12.9 yrs |
| G&A cut ±10 pts | 12.9 yrs | 11.3 yrs |

