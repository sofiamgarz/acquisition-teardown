# Eventbrite: acquisition teardown

Bending Spoons agreed to buy Eventbrite on 2025-12-02 for $4.50 per share in cash, about $500.0M for the equity ([source](https://businesswire.com/news/home/20251202408560/en/Eventbrite-Enters-into-Definitive-Agreement-to-Be-Acquired-by-Bending-Spoons-for-Roughly-$500-Million-to-Accelerate-Eventbrites-Next-Phase-of-Growth)). Figures below come from Eventbrite's own 10-K filings (SEC XBRL data); FY2024 is the last full year reported before the deal.

## Key findings

- Revenue grew -0.1% a year over the 5 years to FY2024; growth in FY2024 was -0.3%.
- R&D was the largest cost line at 29.3% of revenue; the three opex lines together took 79.2%.
- Stock-based compensation was 15.3% of revenue: operating margin is -9.5% with it and 5.8% without it.
- The buyer paid $500.0M for the equity, got $441.5M of cash and short-term investments ($300.2M of it owed to customers, so not really the buyer's) and took on $240.7M of debt, so the business itself cost about $599.4M (1.8x revenue).
- At the FY2024 free cash flow of $27.3M, the price would take 22.0 yrs to earn back (4.6% a year).
- With flat revenue, a 5-year payback needs an equal 69.8% cut to R&D, S&M and G&A.
- With flat revenue, a 7-year payback needs an equal 52.0% cut to R&D, S&M and G&A.
- With flat revenue, a 10-year payback needs an equal 38.7% cut to R&D, S&M and G&A.

## Financial history

|  | FY2019 | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 (base) | FY2025 |
|---|---|---|---|---|---|---|---|
| Revenue | $326.8M | $106.0M | $187.1M | $260.9M | $326.1M | $325.1M | $291.8M |
| Revenue growth | 12.1% | -67.6% | 76.5% | 39.4% | 25.0% | -0.3% | -10.2% |
| Gross margin | 60.5% | 41.2% | 62.4% | 65.2% | 68.4% | 69.7% | 67.6% |
| R&D / revenue | 19.6% | 51.5% | 35.4% | 33.1% | 30.1% | 29.3% | 24.9% |
| S&M / revenue | 31.5% | 79.5% | 19.2% | 18.9% | 22.9% | 28.3% | 27.8% |
| G&A / revenue | 30.8% | 97.3% | 44.0% | 31.2% | 28.0% | 21.6% | 23.9% |
| Operating margin | -21.4% | -187.0% | -36.2% | -17.9% | -12.6% | -9.5% | -8.9% |
| SBC / revenue | 11.5% | 37.9% | 25.4% | 20.4% | 16.9% | 15.3% | 11.1% |
| Op. margin excl. SBC | -9.9% | -149.1% | -10.8% | 2.5% | 4.3% | 5.8% | 2.2% |
| Free cash flow | $16.4M | -$164.2M | $83.3M | $4.2M | $11.8M | $27.3M | $13.8M |
| FCF margin | 5.0% | -154.9% | 44.5% | 1.6% | 3.6% | 8.4% | 4.7% |
| Rule of 40 (growth + FCF margin) | 17.1% | -222.5% | 121.0% | 41.0% | 28.6% | 8.1% | -5.5% |

## What the buyer paid

| Item | FY2024 |
|---|---|
| Equity value (deal price) | $500.0M |
| − Cash and short-term investments | $441.5M |
| + Cash owed to customers (held, not owned) | $300.2M |
| + Debt | $240.7M |
| = Enterprise value | $599.4M |
| EV / revenue | 1.8x |
| EV / gross profit | 2.6x |
| EV / free cash flow | 22.0x |
| EV / operating income excl. SBC | 31.7x |

## Turnaround scenarios

Illustrative assumptions applied to the base year, not Bending Spoons' actual plan. Stock-based pay is kept as a cost (a private owner pays it in cash); one-off charges are excluded; free cash flow = operating profit after 25% tax + amortisation of acquired intangibles (depreciation assumed equal to maintenance capex).

| Scenario | Revenue change | Cuts R&D / S&M / G&A | Revenue | Op. margin | FCF | EV payback |
|---|---|---|---|---|---|---|
| Status quo | 0.0% | 0.0% / 0.0% / 0.0% | $325.1M | -9.5% | -$22.5M | never |
| Lean operations | 0.0% | 25.0% / 35.0% / 35.0% | $325.1M | 15.3% | $45.6M | 13.1 yrs |
| Deep restructuring + price rise | -5.0% | 50.0% / 60.0% / 50.0% | $308.8M | 33.0% | $84.8M | 7.1 yrs |

## Sensitivity: EV payback in years

Rows change revenue; columns apply the same cut to R&D, S&M and G&A.

|  | Cut 0.0% | Cut 20.0% | Cut 40.0% | Cut 60.0% |
|---|---|---|---|---|
| Revenue -20.0% | never | never | 21.1 | 8.9 |
| Revenue -10.0% | never | 94.8 | 13.2 | 7.1 |
| Revenue 0.0% | never | 25.2 | 9.6 | 5.9 |
| Revenue 10.0% | 3670.6 | 14.7 | 7.5 | 5.1 |

## Uncertainty: Monte Carlo

2,000 simulated outcomes (seed 7). Each draws a revenue change ~ Normal(-5.0%, 8.0%), a gross-margin change ~ Normal(1.0%, 2.0%) and an equal opex cut ~ Triangular(20.0%, 40.0%, 60.0%).

| Measure | Value |
|---|---|
| P(payback ≤ 7 years) | 8.2% ± 0.6% |
| Payback, 10th / 50th / 90th percentile | 7.2 yrs / 10.7 yrs / 21.9 yrs |
| IRR over 7 years, 10th / 50th / 90th percentile | -3.6% / 9.1% / 17.5% |
| P(IRR ≥ 10%) | 46.2% |

## Sensitivity of the 'Lean operations' payback

Elasticity = % change in payback for a 1% change in the input (exact derivative).

| Input | Elasticity |
|---|---|
| S&M cut | -0.53 |
| G&A cut | -0.40 |
| R&D cut | -0.39 |
| Tax rate | +0.27 |

| Input moved | Payback (down) | Payback (up) |
|---|---|---|
| Revenue change ±5 pts | 16.1 yrs | 11.1 yrs |
| R&D cut ±10 pts | 15.6 yrs | 11.4 yrs |
| S&M cut ±10 pts | 15.5 yrs | 11.4 yrs |
| G&A cut ±10 pts | 14.9 yrs | 11.8 yrs |
| Gross margin ±2 pts | 14.7 yrs | 11.9 yrs |
| Tax rate ±5 pts | 12.5 yrs | 13.9 yrs |

## Caveats

Eventbrite's cash includes ticket money it holds for event creators before paying it out ('accounts payable, creators'). The model subtracts that liability from usable cash; ignoring it would understate the price paid by about $300M. Eventbrite also pays creators advances, which this model does not net off.

