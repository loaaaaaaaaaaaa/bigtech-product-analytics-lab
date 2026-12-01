# Metric dictionary

## Retail metrics

| Metric | Definition | Grain |
|---|---|---|
| Valid merchandise revenue | Sum of quantity × unit price for non-cancelled product lines with positive quantity and price | Invoice line → month/customer/product |
| Order | Distinct non-cancelled invoice ID on valid merchandise lines | Invoice |
| Purchasing customers | Distinct non-null customer IDs with a valid sale | Customer |
| Average order value | Valid merchandise revenue ÷ valid orders | Month / overall |
| Revenue per customer | Valid merchandise revenue ÷ purchasing customers | Month / overall |
| Month-index retention | Distinct customers active in month *m* since first-purchase month ÷ cohort customers | Cohort × month index |
| RFM recency | Days from a customer's latest valid purchase to the dataset snapshot | Customer |
| RFM frequency | Distinct valid invoices | Customer |
| RFM monetary | Valid merchandise revenue | Customer |
| Champions revenue share | Revenue of Champions ÷ total customer revenue | RFM segment |

## Experiment metrics

| Metric | Definition | Type |
|---|---|---|
| Day-1 retention | Player returned one day after install | Primary/secondary retention metric |
| Day-7 retention | Player returned seven days after install | Primary/guardrail metric |
| Game rounds | Total rounds in the first 14 days | Secondary engagement metric |
| Extreme-user rate | Share of players with at least 1,000 rounds | Robustness diagnostic |
| SRM p-value | Chi-square test of observed versus 50/50 allocation | Experiment validity diagnostic |
| Absolute lift | Treatment rate − control rate | Effect size |
| Relative lift | Absolute lift ÷ control rate | Effect size |

## Deliberate exclusions

- Cancellations and negative-quantity lines are not treated as sales.
- Non-product codes such as postage, manual adjustments and bank charges are
  excluded from merchandise revenue and product rankings.
- Missing-customer transactions remain in warehouse facts but not in
  customer-level metrics.
- No segment result is invented for Cookie Cats because the extract has no valid
  pre-treatment covariates.

