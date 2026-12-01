# Data model

```mermaid
erDiagram
    dim_customer ||--o{ fact_sales : customer_id
    dim_product ||--o{ fact_sales : stock_code
    dim_date ||--o{ fact_sales : date_key
    dim_customer ||--o{ fact_returns : customer_id
    dim_product ||--o{ fact_returns : stock_code
    dim_date ||--o{ fact_returns : date_key
    experiment_users {
        int userid
        string version
        string variant
        int sum_gamerounds
        int retention_1
        int retention_7
    }
```

`fact_sales` contains valid merchandise sale lines. `fact_returns` contains
cancellations and negative-quantity product lines. Technical adjustments are
excluded before the warehouse load.

