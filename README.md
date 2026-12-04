# Acquisition Teardown

**What did Bending Spoons buy, and what could it buy next?**

Bending Spoons buys mature software and internet companies, restructures them and runs them for cash. Three of its targets were listed in the US before the deal: **Brightcove**, **Vimeo** and **Eventbrite**. Each one filed audited 10-K annual reports with the SEC first. This project reads those filings the way a buyer would:

1. **What the business really cost.** It goes from the headline price to enterprise value.
2. **Where the money went.** It breaks down each company's costs.
3. **How deep the restructuring must be** for the price to pay back.
4. **How sure we can be.** It uses exact sensitivities and Monte Carlo simulation.

It then turns the same lens on **the whole US-listed market**. It screens about 3,800 companies for ones that look like past targets and would pay back at a takeover price.

All of it is in plain Python, with **no third-party runtime dependencies**. That includes the SVG charts, the IRR solver and the Monte Carlo engine. It has 61 tests and runs CI on every push.

<p align="center">
  <img src="docs/figures/screen_map.svg" alt="Scatter of listed software companies by growth and valuation, coloured by chance of payback, with the three past deals outlined" width="100%">
</p>

---

## Contents

1. [Findings at a glance](#1-findings-at-a-glance)
2. [Part I: the three deals](#2-part-i-the-three-deals)
3. [Part II: who could be next?](#3-part-ii-who-could-be-next)
4. [The finance behind it](#4-the-finance-behind-it)
5. [The mathematics behind it](#5-the-mathematics-behind-it)
6. [The engineering behind it](#6-the-engineering-behind-it)
7. [Limitations](#7-limitations)
8. [Quickstart and CLI](#8-quickstart-and-cli)
9. [Data sources](#9-data-sources)

---

## 1. Findings at a glance

| | Brightcove | Vimeo | Eventbrite |
|---|---:|---:|---:|
| Deal announced | Nov 2024 | Sep 2025 | Dec 2025 |
| Headline price (equity) | $233.0M | $1.38B | $500.0M |
| **Enterprise value** (what the business cost) | **$214.4M** | **$1.05B** | **$599.4M** |
| EV / revenue | 1.1x | 2.5x | 1.8x |
| Revenue growth, last year before the deal | −4.7% | 0.0% | −0.3% |
| Operating margin (GAAP) | −10.8% | 4.5% | −9.5% |
| Operating margin excluding stock-based pay | −3.8% | 12.3% | 5.8% |
| Free-cash-flow margin | −5.5% | 13.6% | 8.4% |
| Equal opex cut needed for a 7-year payback (flat revenue) | 39.5% | 59.0% | 52.0% |
| Monte Carlo: P(payback ≤ 7 years) | 42.2% | 2.4% | 8.2% |
| Monte Carlo: median 7-year IRR | 14.9% | 9.1% | 9.1% |

1. **All three had stopped growing.** This buyer is not paying for growth. It pays for a cost base it can reshape.
2. **Headline prices mislead.** About $300M of Eventbrite's cash was ticket money owed to event creators. Counting that, the business cost **$599M, about 20% more than the $500M headline**.
3. **Stock-based pay hides real costs.** At Eventbrite it was 15.3% of revenue. That is the difference between a +5.8% "adjusted" margin and a −9.5% real one.
4. **Moderate cuts are not enough.** Assume cost cuts of 20–60% (most likely 40%). Then Vimeo earns its price back within 7 years in only about 2% of simulated outcomes. With flat revenue, a 7-year payback needs an equal cut of about 59% at Vimeo and 52% at Eventbrite.
5. **Sales & marketing is the strongest cost lever.** Of the cost cuts, it has the largest elasticity at all three companies: a 1% bigger S&M cut shortens Brightcove's payback by 0.83%.
6. **The market screen** finds companies that look like past targets but are priced lower. The top 15 are in [Part II](#3-part-ii-who-could-be-next).

---

## 2. Part I: the three deals

### 2.1 Revenue had flattened before every deal

<img src="docs/figures/revenue_history.svg" alt="Revenue lines for the three companies, all flattening before the deal" width="100%">

Eventbrite's 2020 drop is the pandemic: there were no live events. Vimeo grew 44% and 38% in 2020–21, then stalled. Brightcove grew about 4% a year over the five years to 2023, then shrank.

### 2.2 Where each dollar of revenue went

<img src="docs/figures/cost_structure.svg" alt="Stacked bars of costs as a share of revenue for each company" width="100%">

The dashed line is revenue. Anything past it is a loss. All three spent **72–79% of revenue on R&D, sales and admin**. A mature software company run for cash typically spends far less. That gap is the opportunity.

### 2.3 Stock-based pay changes the story

<img src="docs/figures/margins.svg" alt="Grouped bars of GAAP margin, margin excluding stock-based pay, and free-cash-flow margin" width="100%">

Companies often report "adjusted" margins that leave out stock-based compensation (SBC). Shareholders still pay for it, through dilution. A private owner has no stock to hand out, so it must pay those salaries in cash. **This model always treats SBC as a cost.**

### 2.4 From headline price to enterprise value

<img src="docs/figures/ev_bridge_eventbrite.svg" alt="Waterfall from Eventbrite's $500M deal price to $599M enterprise value" width="100%">

<details>
<summary>Brightcove and Vimeo bridges</summary>

<img src="docs/figures/ev_bridge_brightcove.svg" alt="Brightcove EV bridge" width="100%">
<img src="docs/figures/ev_bridge_vimeo.svg" alt="Vimeo EV bridge" width="100%">
</details>

The buyer pays for the shares, but it also gets the company's cash and takes on its debt. So the real price of the *business* is the **enterprise value**. Eventbrite's case is subtle. Its balance sheet shows $441M of cash and short-term investments, but $300M of that is owed to event creators ("accounts payable, creators"). That money behaves like debt, so the model treats it that way. See [§4.2](#42-equity-value-vs-enterprise-value).

### 2.5 How deep must the restructuring be?

| Brightcove | Vimeo | Eventbrite |
|---|---|---|
| <img src="docs/figures/payback_heatmap_brightcove.svg" alt="Brightcove payback heatmap"> | <img src="docs/figures/payback_heatmap_vimeo.svg" alt="Vimeo payback heatmap"> | <img src="docs/figures/payback_heatmap_eventbrite.svg" alt="Eventbrite payback heatmap"> |

Each cell shows the years needed to earn back the enterprise value. Columns apply the same cut to R&D, S&M and G&A; rows change revenue. With no cuts, payback takes decades or never comes. With 60% cuts, all three pay back in about 5–8 years even if revenue falls 10%.

### 2.6 What moves the answer most

<img src="docs/figures/tornado_vimeo.svg" alt="Tornado chart of Vimeo's payback sensitivity" width="100%">

<details>
<summary>Brightcove and Eventbrite</summary>

<img src="docs/figures/tornado_brightcove.svg" alt="Brightcove tornado" width="100%">
<img src="docs/figures/tornado_eventbrite.svg" alt="Eventbrite tornado" width="100%">
</details>

A tornado chart moves one input at a time and sorts the inputs by impact. Revenue and the S&M cut dominate. The tax rate matters least. The exact derivatives behind these charts are in [§5.2](#52-exact-sensitivities).

### 2.7 Uncertainty: Monte Carlo simulation

<img src="docs/figures/payback_distribution.svg" alt="Histogram of simulated payback periods for each deal" width="100%">
<img src="docs/figures/irr_distribution.svg" alt="Histogram of simulated 7-year IRRs for each deal" width="100%">

Each deal is run 2,000 times with random draws for the revenue change, the margin change, the size of the cuts and the exit price. See [§5.4](#54-monte-carlo-simulation) for the method.

- **Brightcove** was the cheapest relative to its costs. It has a 42% chance of paying back within 7 years and a median IRR of 14.9%.
- **Vimeo and Eventbrite** have a median IRR of about 9%. That is close to a typical cost of capital, so these deals only beat it if the cuts land at the deep end of the range.

---

## 3. Part II: who could be next?

> **This is the output of a quantitative screen, not a prediction or investment advice.** It knows nothing about pending deals, legal constraints or a company's willingness to sell.

### 3.1 Method

```mermaid
flowchart LR
    A["~3,800 US-listed filers<br/>(SEC frames, FY2025)"] --> B["Numeric pre-filter<br/>revenue, gross margin, R&D"]
    B --> C["Industry + filer filter<br/>software/internet SIC, 10-K filer"]
    C --> D["Maturity + size filter<br/>growth ≤ 10%, offer ≤ $6B"]
    D --> E["Price at 80% premium<br/>→ enterprise value"]
    E --> F["Monte Carlo<br/>P(payback ≤ 7y)"]
    E --> G["Gaussian kernel<br/>resemblance to past deals"]
    F --> H["Score = resemblance × probability"]
    G --> H
```

1. **Filter.** Keep US annual filers (10-K) in software and internet industry codes (SIC 7370–7374, 7389, 7310, 2741, 4899, 8200) that meet all of these:
   - revenue of $100M–$5B
   - gross margin ≥ 55%
   - R&D ≥ 5% of revenue
   - growth ≤ 10%

   34 companies pass.
2. **Price.** Each company's market value comes from its latest share price × diluted shares. Add an **80% takeover premium**, in line with the reported premiums of about 82% (Eventbrite) and 90% (Brightcove). Then go to enterprise value with the latest quarter's cash and debt.
3. **Economics.** Run the same turnaround Monte Carlo used for the past deals, and record P(payback ≤ 7 years).
4. **Resemblance.** Compare each company with the three deals on five features: growth, gross margin, opex/revenue, SBC/revenue and log(EV/revenue). Use a Gaussian kernel on standardized features (see [§5.5](#55-standardization-and-kernel-similarity)).
5. **Score = resemblance × probability.** A company needs both to rank high. Cheap but unlike past targets scores low, and so does similar but too expensive.

### 3.2 Results

<img src="docs/figures/screen_ranking.svg" alt="Ranking of the top 15 companies by score" width="100%">

| # | Company | Revenue | Growth | Market cap | EV at offer | EV/rev | Cut for 7y | P(≤7y) | Resembles |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | Definitive Healthcare (DH) | $241.5M | −4.2% | $159.1M | $246.1M | 1.0x | 18.8% | 90.6% | Eventbrite |
| 2 | Upwork (UPWK) | $787.8M | 2.4% | $986.3M | $1.47B | 1.9x | 29.7% | 64.9% | Vimeo |
| 3 | Commerce.com (CMRC) | $342.3M | 2.8% | $282.9M | $503.8M | 1.5x | 34.7% | 54.4% | Vimeo |
| 4 | 8x8 (EGHT) | $735.8M | 2.9% | $298.6M | $743.4M | 1.0x | 22.7% | 86.0% | Brightcove |
| 5 | Playtika (PLTK) | $2.76B | 8.1% | $773.5M | $3.18B | 1.2x | 18.1% | 93.1% | Vimeo |
| 6 | ZoomInfo (GTM) | $1.25B | 2.9% | $949.0M | $2.80B | 2.2x | 29.4% | 65.3% | Vimeo |
| 7 | Huckleberry.ai (HUCK) | $318.9M | 0.6% | $149.5M | $244.0M | 0.8x | 30.5% | 70.7% | Eventbrite |
| 8 | Kaltura (KLTR) | $180.9M | 1.2% | $179.6M | $314.2M | 1.7x | 48.5% | 14.0% | Vimeo |
| 9 | Rapid7 (RPD) | $859.8M | 1.9% | $1.27B | $1.86B | 2.2x | 49.6% | 12.6% | Eventbrite |
| 10 | DHI Group (DHX) | $127.8M | −9.9% | $168.3M | $329.8M | 2.6x | 43.1% | 28.0% | Vimeo |

Prices as of 3 Dec 2026. The full ranking is in [`reports/screen.md`](reports/screen.md) and [`reports/screen.csv`](reports/screen.csv).

How to read it:
- **Kaltura** is the closest match to past deals (resemblance 0.54). Like Vimeo and Brightcove, it is a video platform. At an 80% premium, though, it would need about a 49% cut to pay back in 7 years.
- **Definitive Healthcare** and **8x8** rank high because they are cheap. Their enterprise value is about 1x revenue, so moderate cuts are enough.
- Some names, like **Upland** and **Shutterstock**, show a near-certain payback but almost no resemblance. Their share prices have collapsed, so the "cheapness" may reflect distress the model cannot see.

---

## 4. The finance behind it

### 4.1 The three financial statements

| Statement | What it measures | Lines used here |
|---|---|---|
| Income statement | Revenue and costs over a year | Revenue, cost of revenue, R&D, S&M, G&A (or SG&A), operating income, SBC, amortisation |
| Cash flow statement | Cash in and out over a year | Cash from operations, capex, capitalised software |
| Balance sheet | What the company owns and owes on one date | Cash, short-term investments, debt, funds owed to customers |

The income statement follows *accrual* accounting: revenue counts when it is earned and costs when they are incurred. The cash flow statement shows when cash actually moves. The two differ through non-cash charges (depreciation, amortisation, SBC) and working capital.

### 4.2 Equity value vs enterprise value

```math
\text{EV} \;=\; \underbrace{\text{equity price}}_{\text{what is paid for the shares}} \;-\; \underbrace{(\text{cash} + \text{short-term investments} - \text{customer funds owed})}_{\text{usable cash acquired}} \;+\; \text{debt}
```

Enterprise value is the price of the *operating business*, whatever the funding. Cash the buyer receives lowers the real cost; debt it inherits raises it. **Customer funds** are a subtle case. Marketplaces such as Eventbrite collect money for others before paying it out. That cash is on the balance sheet, but an equal liability sits against it, so it is not the buyer's.

### 4.3 Free cash flow and what counts as a cost

```math
\text{FCF} \;=\; \text{cash from operations} \;-\; \text{capex} \;-\; \text{capitalised software}
```

Capitalised software is included because some companies record developer salaries as an investment rather than an expense. Leaving it out would overstate cash generation.

For the forward-looking turnaround model, run-rate FCF is

```math
\text{FCF}_{\text{run-rate}} \;=\; (1-\tau)\,\max(\text{OP},0) + \min(\text{OP},0) \;+\; A
```

where OP is operating profit, τ the tax rate and A the amortisation of acquired intangibles. A is a non-cash charge left over from past acquisitions, and it is added back only for the part not already excluded as a separate line. Depreciation is assumed to equal the capex needed to keep the business running.

### 4.4 Margins, growth and the Rule of 40

| Metric | Definition | Why it matters to this buyer |
|---|---|---|
| Gross margin | (revenue − cost of revenue) / revenue | How much is left to cover everything else. Software runs at 60–85%. |
| Operating margin | operating income / revenue | Profitability after R&D, sales and admin |
| Margin excluding SBC | (operating income + SBC) / revenue | The "adjusted" figure companies promote. Shown for comparison only. |
| CAGR | (end / start)^(1/years) − 1 | Growth smoothed over several years (a geometric mean) |
| Rule of 40 | growth + FCF margin | A common test of a healthy software business: the sum should be ≥ 40% |

### 4.5 Payback, IRR and MOIC

| Measure | Formula | Strength | Weakness |
|---|---|---|---|
| Payback | EV / run-rate FCF | Simple; matches a buy-and-hold owner who never sells | Ignores the time value of money and any exit value |
| FCF yield | run-rate FCF / EV | The reciprocal of payback; compares directly with interest rates | Same as payback |
| NPV | $\sum_t \text{CF}_t/(1+r)^t$ | Accounts for timing at a chosen discount rate | Needs a discount rate |
| IRR | the $r$ with NPV = 0 | A single rate, comparable across deals | Can be ambiguous for unusual cash flows (see [§5.3](#53-irr-as-root-finding)) |
| MOIC | money returned / money invested | Intuitive | Ignores how long it takes |

The IRR model pays the enterprise value at t = 0. Free cash flow then ramps linearly from its actual level to the scenario's run-rate over two years. After seven years the business is sold at 8–14x its final free cash flow. A *takeover premium* is the extra paid above the market price to convince shareholders to sell. In the screen it raises the price that the turnaround has to earn back.

---

## 5. The mathematics behind it

### 5.1 A closed-form solver for the required cut

What equal cut $c$ to all operating-expense lines pays back the enterprise value in $P^*$ years? With gross profit $G$, total opex $L$, tax rate $\tau$ and add-back $A$:

```math
\text{target FCF } F^* = \frac{\text{EV}}{P^*},\qquad
\text{needed OP}^* = \frac{F^* - A}{1-\tau},\qquad
\text{OP}(c) = G - (1-c)\,L
```

Setting $\text{OP}(c) = \text{OP}^*$ gives a single linear equation:

```math
c^* \;=\; 1 - \frac{G - \text{OP}^*}{L}
```

The solver handles three cases. If $c^* \le 0$, no cut is needed. If $c^* > 1$, the target cannot be reached even with zero opex. Otherwise it returns $c^*$, with no iteration ([`scenario.required_uniform_cut`](src/teardown/scenario.py)). A test checks that applying $c^*$ gives exactly the target payback.

### 5.2 Exact sensitivities

Payback is $P = \text{EV}/F$, so for any input $x$ the chain rule gives

```math
\frac{\partial P}{\partial x} = -\frac{\text{EV}}{F^2}\,\frac{\partial F}{\partial x},
\qquad
\frac{\partial F}{\partial \rho} = (1-\tau)\,R\,(g+\Delta g),\quad
\frac{\partial F}{\partial c_i} = (1-\tau)\,L_i,\quad
\frac{\partial F}{\partial \tau} = -\text{OP}
```

Here $R$ is revenue, $\rho$ the revenue change, $g$ the gross margin and $c_i$ the cut to line $L_i$. The **elasticity** $\varepsilon_x = \frac{\partial P}{\partial x}\cdot\frac{x}{P}$ gives the percentage change in payback for a 1% change in $x$, which allows inputs in different units to be compared. The test suite checks each analytic derivative against a central finite difference $\frac{P(x+h)-P(x-h)}{2h}$, to a relative error of $10^{-4}$.

### 5.3 IRR as root finding

The IRR is the root of $\text{NPV}(r) = \sum_t \text{CF}_t\,(1+r)^{-t}$. The solver ([`finance.irr`](src/teardown/finance.py)) uses a **safeguarded Newton method**:

- A Newton step $r_{k+1} = r_k - \text{NPV}(r_k)/\text{NPV}'(r_k)$ converges quadratically near the root.
- A step is accepted only if it stays inside the current sign-change bracket. Otherwise the method takes a **bisection** step, which is slower (linear) but guaranteed to converge.

**Uniqueness.** Substitute $x = 1/(1+r)$. NPV becomes a polynomial $\sum_t \text{CF}_t\,x^t$. By **Descartes' rule of signs**, its number of positive roots is at most the number of sign changes in its coefficients. A deal pays first and receives later, so there is one sign change and therefore one IRR. A property-style test draws 200 random cash-flow streams and checks that NPV at the returned rate is zero.

### 5.4 Monte Carlo simulation

Each simulated path draws:

| Input | Distribution | Reasoning |
|---|---|---|
| Revenue change ρ | Normal(−5%, 8%), floored at −90% | Price rises and churn usually shrink revenue at first |
| Gross-margin change Δg | Normal(+1 pt, 2 pts) | Hosting and vendor renegotiation |
| Equal opex cut c | Triangular(20%, 40%, 60%) | Bounded, with a most-likely value |
| Exit multiple | Uniform(8x, 14x) FCF | Only used for the IRR |

With $N$ independent paths, the estimated probability $\hat p$ of an event (such as "payback ≤ 7 years") has standard error $\sqrt{\hat p(1-\hat p)/N}$. With $N = 2{,}000$ that is at most 1.1 percentage points, and the reports show it next to every probability. Percentiles use linear interpolation between order statistics (the "type 7" definition). The generator is seeded, so results are reproducible.

### 5.5 Standardization and kernel similarity

The features are on different scales (growth in %, EV/revenue as a multiple), so each is turned into a z-score $z = (x-\mu)/\sigma$ over all candidates and deals. EV/revenue is right-skewed, so it enters as a logarithm. Resemblance to the set of past deals $D$ is then

```math
s(x) \;=\; \frac{1}{|D|}\sum_{d\in D} \exp\!\left(-\frac{\lVert z(x)-z(d)\rVert^2}{2h^2}\right)
```

This is a Gaussian **kernel density estimate** of the buyer's revealed preferences, scaled so that an exact copy of a past deal scores 1. The bandwidth $h = 1$ (one standard deviation) controls how quickly resemblance fades with distance.

### 5.6 Charts from first principles

Every figure is drawn by [`charts.py`](src/teardown/charts.py). Two pieces of maths make that work:

- **Linear scales** map data to pixels: $y_{px} = r_0 + (v-d_0)\frac{r_1-r_0}{d_1-d_0}$.
- **Nice tick values** come from Heckbert's algorithm. The step is a "nice" number ($1, 2, 5$ or $10 \times 10^k$) close to range / n, so the axes read 0, 5, 10 instead of 0, 4.3, 8.6.
- **Heatmap colours** interpolate linearly in RGB between green, yellow and red.

---

## 6. The engineering behind it

### 6.1 Architecture

```mermaid
flowchart TB
    subgraph Data
        SEC[sec.py<br/>cached HTTP, rate limit, 404 cache]
        U[universe.py<br/>market-wide frames, SIC, filer type]
        M[market.py<br/>share prices]
    end
    subgraph Model
        ST[statements.py<br/>XBRL → clean annual statements]
        ME[metrics.py<br/>margins, growth, FCF]
        D[deals.py<br/>EV bridge]
        SC[scenario.py<br/>turnaround + closed-form solver]
        SE[sensitivity.py<br/>gradients, tornado]
        MC[montecarlo.py<br/>simulation, quantiles]
        FI[finance.py<br/>NPV, IRR, MOIC]
        SCR[screen.py<br/>filters, kernel similarity, ranking]
    end
    subgraph Output
        CH[charts.py<br/>SVG library]
        FG[figures.py]
        R[report.py<br/>Markdown, CSV, HTML]
        X[simulator_export.py]
    end
    SEC --> ST & U
    U --> SCR
    M --> SCR
    ST --> ME & D --> SC
    SC --> SE & MC
    FI --> MC
    MC --> SCR
    SC & SE & MC & SCR --> FG --> CH
    FG & ME --> R
    SC --> X
    CLI[cli.py] --> R & FG & X
```

### 6.2 Data pipeline

| Problem | Solution |
|---|---|
| Companies tag the same line with different XBRL concepts and switch between years | Each field has a ranked list of concepts; for each year the first one present wins ([`statements.CONCEPTS`](src/teardown/statements.py)) |
| Figures get restated in later filings | For each year, the value from the most recently filed 10-K wins |
| 10-Ks also contain quarterly figures | Flows are kept only if the period lasts 350–380 days; balances only if they are point-in-time |
| Some firms report one SG&A line instead of S&M and G&A | The model falls back to SG&A and gives it the average of the S&M and G&A cuts |
| Screening ~3,800 companies one by one would mean ~6 GB of downloads | **SEC frames** return one concept for every filer in one request: 74 requests, 18 MB |
| The SEC allows 10 requests per second and wants a contact address in the User-Agent | A request pause, the `SEC_USER_AGENT` variable and a clear error when the SEC refuses |
| Foreign filers quote prices per depositary share (ADS), but report shares in ordinary units | Only companies that file 10-Ks are screened |
| Networks fail and data changes | Every response is cached on disk (404s too); `--refresh` downloads again |

### 6.3 Design choices

- **No runtime dependencies.** The project uses only the standard library: `urllib`, `tomllib`, `dataclasses`, `random`, `statistics`. It installs instantly, and every algorithm is visible in the code rather than hidden in a library.
- **Pure functions and immutable dataclasses.** The models never touch the network or disk, which makes them easy to test with small hand-checkable inputs.
- **Configuration as data.** Deals, scenarios, screen filters and Monte Carlo assumptions live in TOML files in [`config/`](config/). Changing an assumption never requires a code change.
- **Reproducible.** The Monte Carlo is seeded, prices are cached with their date, and reports are regenerated from the cache.

### 6.4 Testing

| Kind | Examples |
|---|---|
| Unit, hand-checked | A small company whose every ratio can be verified by hand |
| Data edge cases | Restatements, quarterly figures in 10-Ks, concept fallbacks, SG&A-only companies |
| Numerical verification | Analytic derivatives vs finite differences; the solver hits its target exactly |
| Property-style | IRR is a root of NPV on 200 random cash-flow streams; nice ticks always cover the range with 1/2/5 steps |
| Statistical | Seeded draws are reproducible and in range; standard-error formula; cheaper deals have higher payback probability |
| Output | Every chart is valid XML and escapes text; the CLI runs end to end offline |

```bash
pytest -q          # 61 tests, no network, < 1 second
ruff check src tests && ruff format --check src tests
```

CI (GitHub Actions) runs linting, formatting checks and the tests on every push.

---

## 7. Limitations

- **The scenarios are illustrative.** They are not Bending Spoons' actual plans. The cut distributions are assumptions, not estimates.
- **One-year snapshot.** The turnaround model applies changes to the last full year. It does not model working capital, multi-year revenue decay or price elasticity per customer group.
- **Screen data.** It uses the latest fiscal year (FY2025) and the latest quarter's balance sheet. Debt detection depends on tagging, so some convertible notes or leases may be missed. The screen does not know about pending mergers, controlling shareholders or distress.
- **Eventbrite** pays creators advances, and the model does not net them off.
- **Survivorship.** Only companies still trading have a price, so the screen ignores companies already taken private.

---

## 8. Quickstart and CLI

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'
export SEC_USER_AGENT="Your Name your@email.com"   # required by the SEC

teardown report                         # everything: deal reports, screen, figures, dashboard
teardown show vimeo                     # one deal report in the terminal
teardown screen                         # market screen only
teardown export eventbrite --scenario 2 # inputs for the leverage simulator
teardown report --no-screen             # deals only, no market data
teardown --refresh report               # re-download SEC data and prices
```

| Output | Where |
|---|---|
| Deal reports | [`reports/brightcove.md`](reports/brightcove.md), [`reports/vimeo.md`](reports/vimeo.md), [`reports/eventbrite.md`](reports/eventbrite.md) |
| Market screen | [`reports/screen.md`](reports/screen.md), [`reports/screen.csv`](reports/screen.csv) |
| Figures (SVG) | [`docs/figures/`](docs/figures/) |
| HTML dashboard | [`reports/index.html`](reports/index.html) (open it in a browser; hover for values) |

To add a deal, add an entry to [`config/deals.toml`](config/deals.toml). To change assumptions, edit [`config/scenarios.toml`](config/scenarios.toml) or [`config/screen.toml`](config/screen.toml).

With Docker:

```bash
docker build -t teardown .
docker run --rm -e SEC_USER_AGENT="Name email" -v "$PWD/reports:/app/reports" teardown report
```

The export command produces inputs for [saas-ma-leverage-simulator](https://github.com/sofiamgarz/saas-ma-leverage-simulator), which models debt-financed versions of these deals with subscriber cohorts.

## 9. Data sources

- Financial statements: [SEC EDGAR XBRL APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) (company facts, frames, submissions)
- Share prices: Yahoo Finance chart endpoint, cached with the date read
- Deal terms: the announcement linked for each deal in [`config/deals.toml`](config/deals.toml)

MIT licence.
