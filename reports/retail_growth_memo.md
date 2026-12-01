# Retail Growth Analysis

## Executive question

Where is revenue concentrated, which customer groups should be prioritized, and
where does the customer lifecycle leak?

## Data and method

- Source: UCI Machine Learning Repository, Online Retail II (CC BY 4.0).
- Grain: one invoice line.
- Valid sales exclude cancellations, non-positive quantities and non-positive prices.
- SQL star schema: `fact_sales`, `fact_returns`, `dim_customer`, `dim_product`, `dim_date`.
- Metrics: revenue, orders, purchasing customers, average order value, monthly revenue
  growth, customer retention, RFM segment value.

## Findings

- Valid sales generated **€19,642,692** across
  **39,516 orders** and **5,942 identified customers**.
- November is the clearest seasonal peak. The latest complete month, 2011-11,
  generated €1,452,113 and is also the highest full month in the sample.
- **Champions** represent 22.6% of identified customers
  but 72.7% of revenue.
- **Loyal** customers add 25.3% of customers and
  14.3% of revenue.
- **At Risk** customers are 12.1% of customers and
  7.8% of revenue, with average recency of
  360 days.
- Average month-1 cohort retention is **21.0%**, compared with
  **18.3%** at month 12. The steepest lifecycle loss occurs in the first month,
  making onboarding and second-purchase conversion the highest-leverage retention lever.

## Recommendations

1. Build a Champions and Loyal nurture program focused on early access and basket expansion;
   these two groups account for roughly
   87.0% of revenue.
2. Launch a targeted win-back test for At Risk customers rather than a blanket discount.
   Measure incremental repeat purchase and margin, not only conversion.
3. Prioritise first-30-day onboarding and a second-order incentive, because month-1
   retention is low and later retention stabilizes around 15%-22%.
4. Plan inventory and campaign capacity around the October-November seasonal peak while
   monitoring December attrition.

## Limitations

- The data is transaction-level and lacks impressions, sessions and web funnel events.
- Profit margin and marketing spend are unavailable, so revenue is not equivalent to profit.
- RFM segments are descriptive, not causal.
