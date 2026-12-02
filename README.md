# Product Analytics Casebook: Retail Growth & A/B Testing

[![CI](https://github.com/loaaaaaaaaaaaa/bigtech-product-analytics-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/loaaaaaaaaaaaa/bigtech-product-analytics-lab/actions/workflows/ci.yml)

I built this casebook to practise a realistic analysis workflow: start with
questions, define metrics, clean the data, run the analysis, and finish with a
decision rather than only a chart.

It uses two public datasets:

1. **Retail growth:** UCI Online Retail II with 1,033,036 invoice lines,
   39,516 valid merchandise orders and 5,942 identified customers.
2. **A/B experiment:** Cookie Cats randomized experiment with 90,189 mobile-game
   players.

![Streamlit dashboard preview](assets/dashboard_preview.png)

| Customer segmentation | Experiment evaluation |
|---|---|
| ![Customer segments](assets/customer_segments_preview.png) | ![A/B experiment](assets/ab_experiment_preview.png) |

## Headline results

### Retail growth

- Valid merchandise revenue: **€19.64M**.
- Champions are **22.6%** of identified customers but **72.7%** of revenue.
- Average month-1 cohort retention is **21.0%**.
- November is the strongest seasonal month; onboarding and second-purchase
  conversion are the highest-leverage lifecycle levers.

### Cookie Cats A/B test

- Day-7 retention falls by **0.82 percentage points** in `gate_40`
  (BH-adjusted p = 0.003), with a 95% CI of [-1.33pp, -0.31pp].
- One extreme user played 49,854 rounds. After excluding that user, the mean
  game-round difference is only -0.04 and no meaningful engagement gain remains.
- Decision: **do not roll out gate_40**.

## Scope

The retail part focuses on revenue concentration and customer lifecycle. The
experiment part focuses on whether gate_40 improves retention or engagement.
Both analyses use the same treated sales/experiment data that feed the reports
and dashboard; there are no manually typed result tables.

Several modelling choices are documented in
[docs/analysis_log.md](docs/analysis_log.md), including the decision to separate
returns and non-product adjustment codes, and why subgroup effects were not
invented for Cookie Cats.

The actual construction and review timeline is recorded in
[docs/project_timeline.md](docs/project_timeline.md).

## Architecture

```text
raw public data
      ↓
Python data-quality cleaning
      ↓
DuckDB star schema
      ↓
reusable SQL metric layer
      ↓
notebooks / Streamlit / Excel
      ↓
decision memos and executive summary
```

## Repository layout

```text
.
├── data/raw/                 # downloaded public data, ignored by Git
├── data/processed/           # small aggregated results
├── sql/                      # reusable analytical SQL
├── src/
│   ├── prepare_data.py
│   ├── build_database.py
│   ├── retail_analysis.py
│   ├── ab_test_analysis.py
│   ├── create_excel.py
│   ├── create_reports.py
│   └── run_pipeline.py
├── dashboard/app.py
├── excel/
├── reports/
├── tests/
└── requirements.txt
```

## Run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.run_pipeline
```

Run the dashboard:

```powershell
streamlit run dashboard/app.py
```

Run tests:

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

## Key SQL examples

- `sql/01_monthly_kpis.sql`: monthly revenue, orders, customers, AOV and MoM
  growth using CTEs and window functions.
- `sql/02_rfm_segments.sql`: NTILE-based RFM scoring and segment aggregation.
- `sql/03_cohort_retention.sql`: customer acquisition cohorts and month-index
  retention matrix.
- `sql/04_product_country_analysis.sql`: product and country contribution.
- `sql/05_ab_metrics.sql`: experiment summary.
- `sql/06_ab_sample_ratio.sql`: sample allocation audit.

## Data quality

- Raw rows: 1,033,036.
- Exact duplicate rows removed before the warehouse build.
- Non-product adjustment codes are excluded from merchandise sales.
- Returns and cancellations are kept in `fact_returns`.
- The warehouse contains zero orphan date keys and zero orphan product keys.
- Cookie Cats contains 90,189 unique users with no duplicate user IDs.

## Reports

- [Retail growth memo](reports/retail_growth_memo.md)
- [Cookie Cats decision memo](reports/ab_decision_memo.md)
- [Executive summary](reports/executive_summary.md)

## Limitations

- Retail data lacks impressions and website funnel events.
- Profit margin and marketing spend are unavailable.
- Cookie Cats data has no pre-treatment covariates in this extract, so no
  fabricated subgroup effect analysis is reported.
- The experiment SRM result is above a strict 0.1% alarm threshold but below 1%;
  this is documented as a monitoring risk.
- The last retail month is partial and is marked in the dashboard.

## Next steps

- Join retail transactions to advertising cost or margin data before recommending
  budget changes.
- Run a new win-back A/B test for At Risk customers and estimate incremental
  profit rather than raw conversion.
- Repeat the gate experiment with pre-treatment covariates and a pre-registered
  segment analysis.

## Data sources and licenses

- Online Retail II: Daqing Chen, UCI Machine Learning Repository,
  DOI `10.24432/C5CG6D`, CC BY 4.0.
- Cookie Cats: public DataCamp/Kaggle community experiment extract; raw data is
  not redistributed in this repository. See `data/raw/README.md`.

