# Who could be next? A screen of listed companies

> Output of a quantitative screen, not a prediction or investment advice. It does not know about pending deals, legal constraints or a company's willingness to sell.

Prices as of 2026-12-03. Fundamentals: each company's latest fiscal year in SEC filings; cash and debt from the latest quarter. Offer price = market value + 80.0% premium.

**Filters:** software/internet industry codes, US annual filer (10-K), revenue $100.0M–$5.00B, gross margin ≥ 55.0%, R&D ≥ 5.0% of revenue, growth ≤ 10.0%, offer ≤ $6.00B. 34 companies passed.

**Score** = resemblance to past deals (Gaussian kernel, 0–1) × probability of a ≤7-year payback (2,000 Monte Carlo paths).

| # | Company | Revenue | Growth | Gross margin | Opex | SBC | Market cap | EV at offer | EV/rev | Cut for 7y | P(≤7y) | Resemblance | Closest deal | Score |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Definitive Healthcare Corp. (DH) | $241.5M | -4.2% | 75.9% | 69.6% | 12.1% | $159.1M | $246.1M | 1.0x | 18.8% | 90.6% | 0.35 | Eventbrite | 0.322 |
| 2 | UPWORK, INC (UPWK) | $787.8M | 2.4% | 77.8% | 60.4% | 8.3% | $986.3M | $1.47B | 1.9x | 29.7% | 64.9% | 0.32 | Vimeo | 0.210 |
| 3 | Commerce.com, Inc. (CMRC) | $342.3M | 2.8% | 78.7% | 77.7% | 6.9% | $282.9M | $503.8M | 1.5x | 34.7% | 54.4% | 0.37 | Vimeo | 0.202 |
| 4 | 8X8 INC /DE/ (EGHT) | $735.8M | 2.9% | 64.6% | 62.0% | 2.8% | $298.6M | $743.4M | 1.0x | 22.7% | 86.0% | 0.21 | Brightcove | 0.185 |
| 5 | Playtika Holding Corp. (PLTK) | $2.76B | 8.1% | 72.5% | 72.4% | 3.0% | $773.5M | $3.18B | 1.2x | 18.1% | 93.1% | 0.19 | Vimeo | 0.174 |
| 6 | ZoomInfo Technologies Inc. (GTM) | $1.25B | 2.9% | 84.0% | 64.3% | 9.3% | $949.0M | $2.80B | 2.2x | 29.4% | 65.3% | 0.26 | Vimeo | 0.172 |
| 7 | Huckleberry.ai, Inc. (HUCK) | $318.9M | 0.6% | 75.0% | 87.3% | 17.6% | $149.5M | $244.0M | 0.8x | 30.5% | 70.7% | 0.19 | Eventbrite | 0.134 |
| 8 | KALTURA INC (KLTR) | $180.9M | 1.2% | 70.6% | 72.8% | 9.1% | $179.6M | $314.2M | 1.7x | 48.5% | 14.0% | 0.54 | Vimeo | 0.075 |
| 9 | Rapid7, Inc. (RPD) | $859.8M | 1.9% | 70.3% | 69.0% | 12.1% | $1.27B | $1.86B | 2.2x | 49.6% | 12.6% | 0.49 | Eventbrite | 0.062 |
| 10 | DHI GROUP, INC. (DHX) | $127.8M | -9.9% | 84.7% | 62.4% | 3.8% | $168.3M | $329.8M | 2.6x | 43.1% | 28.0% | 0.12 | Vimeo | 0.033 |
| 11 | Upland Software, Inc. (UPLD) | $216.9M | -21.1% | 74.8% | 54.7% | 4.2% | $3.8M | $210.4M | 1.0x | none | 99.7% | 0.03 | Brightcove | 0.026 |
| 12 | Shutterstock, Inc. (SSTK) | $989.9M | 5.8% | 58.9% | 51.3% | 6.2% | $78.0M | $144.4M | 0.1x | none | 100.0% | 0.01 | Brightcove | 0.008 |
| 13 | ZIPRECRUITER, INC. (ZIP) | $449.0M | -5.3% | 89.2% | 93.6% | 10.6% | $530.2M | $1.03B | 2.3x | 51.2% | 9.2% | 0.08 | Vimeo | 0.007 |
| 14 | McGraw Hill, Inc. (MH) | $2.10B | 0.1% | 80.9% | 48.7% | 1.6% | $2.47B | $6.72B | 3.2x | 58.8% | 5.7% | 0.07 | Vimeo | 0.004 |
| 15 | Angi Inc. (ANGI) | $1.03B | -13.0% | 95.4% | 83.2% | 1.4% | $214.2M | $581.8M | 0.6x | none | 99.8% | 0.00 | Vimeo | 0.003 |

Opex = R&D + S&M + G&A as % of revenue (includes stock-based pay). Cut for 7y = equal cut to those lines needed for a 7-year payback with flat revenue.
