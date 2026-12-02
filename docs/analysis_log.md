# Analysis log

## 2026-12-01: Initial data checks

- Loaded both annual sheets from Online Retail II as invoice lines.
- Found non-product codes such as postage, manual adjustments and bank charges.
  These were separated from merchandise revenue instead of being ranked as
  products.
- Kept cancellations and negative quantities in `fact_returns`.
- Cookie Cats contains 90,189 unique users and no duplicate user IDs.

## 2026-12-01: Metric definitions

- Defined a valid sale as a non-cancelled product line with positive quantity and
  price.
- Used distinct invoice IDs for orders and distinct customer IDs for purchasing
  customers.
- Implemented cohort retention as months since the first valid purchase.
- Used RFM recency, frequency and monetary value at the customer level.

## 2026-12-01: Experiment checks

- Day-1 and day-7 retention are the main product metrics.
- Game rounds are a secondary engagement metric.
- The allocation check produced p=0.0086. I kept this visible in the report
  instead of treating the experiment as perfectly balanced.
- One control user played 49,854 rounds. I repeated the engagement analysis with
  and without that user because the mean is sensitive to it.

## 2026-12-01: Decision

- gate_40 reduced day-7 retention by 0.82 percentage points.
- After excluding the extreme user, there was no meaningful engagement gain.
- Decision: do not roll out gate_40.

## Open questions

- Cookie Cats does not provide pre-treatment covariates, so valid subgroup
  effects cannot be estimated from this file.
- Retail data has revenue but not profit or campaign cost. Recommendations about
  customer incentives therefore need a future cost-aware experiment.
