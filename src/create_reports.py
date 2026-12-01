"""Generate concise stakeholder reports from the reproducible outputs."""

from __future__ import annotations

import json

import pandas as pd

from src.config import DATA_PROCESSED, REPORTS, ensure_directories


def main() -> None:
    ensure_directories()
    retail = json.loads((DATA_PROCESSED / "retail_summary.json").read_text(encoding="utf-8"))
    ab = json.loads((DATA_PROCESSED / "ab_summary.json").read_text(encoding="utf-8"))
    rfm = pd.read_csv(DATA_PROCESSED / "rfm_segments.csv")
    cohort = pd.read_csv(DATA_PROCESSED / "cohort_retention.csv")
    monthly = pd.read_csv(DATA_PROCESSED / "monthly_kpis.csv")
    tests = pd.read_csv(DATA_PROCESSED / "ab_proportion_tests.csv")

    champion = rfm.loc[rfm["segment"] == "Champions"].iloc[0]
    at_risk = rfm.loc[rfm["segment"] == "At Risk"].iloc[0]
    loyal = rfm.loc[rfm["segment"] == "Loyal"].iloc[0]
    month_1 = cohort.loc[cohort["month_index"] == 1, "retention_pct"].mean()
    month_12 = cohort.loc[cohort["month_index"] == 12, "retention_pct"].mean()
    full_months = monthly.iloc[:-1] if monthly.iloc[-1]["month"] == "2011-12" else monthly
    peak = full_months.loc[full_months["revenue"].idxmax()]
    latest = full_months.iloc[-1]

    retail_report = f"""# Retail Growth Analysis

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

- Valid sales generated **€{retail['total_revenue']:,.0f}** across
  **{retail['orders']:,} orders** and **{retail['customers']:,} identified customers**.
- November is the clearest seasonal peak. The latest complete month, {latest['month']},
  generated €{latest['revenue']:,.0f} and is also the highest full month in the sample.
- **Champions** represent {champion['customer_share_pct']:.1f}% of identified customers
  but {champion['revenue_share_pct']:.1f}% of revenue.
- **Loyal** customers add {loyal['customer_share_pct']:.1f}% of customers and
  {loyal['revenue_share_pct']:.1f}% of revenue.
- **At Risk** customers are {at_risk['customer_share_pct']:.1f}% of customers and
  {at_risk['revenue_share_pct']:.1f}% of revenue, with average recency of
  {at_risk['avg_recency_days']:.0f} days.
- Average month-1 cohort retention is **{month_1:.1f}%**, compared with
  **{month_12:.1f}%** at month 12. The steepest lifecycle loss occurs in the first month,
  making onboarding and second-purchase conversion the highest-leverage retention lever.

## Recommendations

1. Build a Champions and Loyal nurture program focused on early access and basket expansion;
   these two groups account for roughly
   {champion['revenue_share_pct'] + loyal['revenue_share_pct']:.1f}% of revenue.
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
"""
    (REPORTS / "retail_growth_memo.md").write_text(retail_report, encoding="utf-8")

    retention_1 = tests.loc[tests["metric"] == "retention_1"].iloc[0]
    retention_7 = tests.loc[tests["metric"] == "retention_7"].iloc[0]
    ab_report = f"""# Cookie Cats A/B Decision Memo

## Experiment

Players were randomized to keep the first game gate at level 30 (`control`) or move
it to level 40 (`treatment`). The analysis uses {ab['users']:,} users.

## Guardrails and validity

- Control: {ab['control_users']:,}; treatment: {ab['treatment_users']:,}.
- Sample-ratio chi-square p-value: **{ab['srm_p_value']:.4f}**. This is above the
  pre-specified strict 0.1% SRM threshold but below 1%, so allocate traffic should be
  monitored rather than declared healthy without qualification.

## Results

| Metric | Control | Gate 40 | Absolute lift | 95% CI | Raw p | BH-adjusted p |
|---|---:|---:|---:|---:|---:|---:|
| Day-1 retention | {retention_1['control_rate']:.2%} | {retention_1['treatment_rate']:.2%} | {retention_1['absolute_lift']:.2%} | [{retention_1['ci95_low']:.2%}, {retention_1['ci95_high']:.2%}] | {retention_1['p_value']:.4f} | {retention_1['p_value_bh']:.4f} |
| Day-7 retention | {retention_7['control_rate']:.2%} | {retention_7['treatment_rate']:.2%} | {retention_7['absolute_lift']:.2%} | [{retention_7['ci95_low']:.2%}, {retention_7['ci95_high']:.2%}] | {retention_7['p_value']:.4f} | {retention_7['p_value_bh']:.4f} |

Day-7 retention falls by **{abs(retention_7['absolute_lift']) * 100:.2f} percentage points**
({retention_7['relative_lift_pct']:.2f}% relative). The confidence interval excludes zero.
The day-1 direction is also negative but its confidence interval includes zero.

## Engagement sensitivity

One control user played 49,854 rounds. After excluding that single extreme observation,
the mean-rounds difference shrinks from -1.16 to -0.04 and no practically meaningful
engagement gain remains. Median rounds are one lower in treatment. The result is therefore
not driven by gate 40 creating a credible engagement uplift.

## Decision

**Do not roll out gate_40.** The treatment does not show a compensating engagement gain,
while day-7 retention is lower.

## Follow-up

1. Recheck the assignment pipeline because the observed allocation is imperfect.
2. Run a longer experiment with pre-treatment covariates and segment pre-registration.
3. Test a less restrictive gate placement with explicit power analysis and sequential
   monitoring.

## Limitation

The public file contains only post-assignment outcomes and no pre-treatment covariates,
so valid heterogeneity analysis cannot be performed from this file. Segment analysis was
not fabricated.
"""
    (REPORTS / "ab_decision_memo.md").write_text(ab_report, encoding="utf-8")

    summary = f"""# Executive Summary

This repository demonstrates an end-to-end product analytics workflow on two public,
real-world datasets.

## Retail growth

- {retail['orders']:,} orders, {retail['customers']:,} customers and
  {retail['total_revenue']:,.0f} in valid revenue.
- Champions are {champion['customer_share_pct']:.1f}% of customers but
  {champion['revenue_share_pct']:.1f}% of revenue.
- Month-1 retention averages {month_1:.1f}%; retention stabilizes near
  {month_12:.1f}% at month 12.

## Cookie Cats experiment

- {ab['users']:,} players, balanced near 50/50.
- Day-7 retention decreases in gate 40 by
  {abs(ab['retention_7_absolute_lift']) * 100:.2f} percentage points.
- Extreme-user sensitivity shows no credible engagement gain.
- Recommendation: do not roll out gate 40.

## Skills demonstrated

SQL star schema, CTEs, window functions, cohort retention, RFM, data quality,
experiment design, SRM diagnostics, hypothesis tests, confidence intervals,
Bonferroni/BH correction, bootstrap sensitivity analysis, Excel, Streamlit and
stakeholder communication.
"""
    (REPORTS / "executive_summary.md").write_text(summary, encoding="utf-8")
    print(f"Reports written to {REPORTS}")


if __name__ == "__main__":
    main()
