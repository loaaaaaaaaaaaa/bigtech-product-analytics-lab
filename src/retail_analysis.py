"""Run reusable SQL analyses against the DuckDB retail warehouse."""

from __future__ import annotations

import json

import duckdb
import pandas as pd

from src.config import DATA_PROCESSED, DB_PATH, SQL, ensure_directories


def main() -> None:
    ensure_directories()
    connection = duckdb.connect(str(DB_PATH), read_only=True)
    outputs = {
        "monthly_kpis": "01_monthly_kpis.sql",
        "rfm_segments": "02_rfm_segments.sql",
        "cohort_retention": "03_cohort_retention.sql",
        "product_country": "04_product_country_analysis.sql",
        "ab_metrics": "05_ab_metrics.sql",
        "ab_sample_ratio": "06_ab_sample_ratio.sql",
    }
    frames = {}
    for name, filename in outputs.items():
        sql = (SQL / filename).read_text(encoding="utf-8")
        frame = connection.execute(sql).df()
        frame.to_csv(DATA_PROCESSED / f"{name}.csv", index=False)
        frames[name] = frame

    quality = connection.execute(
        """
        SELECT
            (SELECT count(*) FROM fact_sales) AS sales_rows,
            (SELECT count(*) FROM fact_returns) AS return_rows,
            (SELECT count(*) FROM fact_sales WHERE customer_id IS NULL) AS sales_without_customer,
            (SELECT count(*) FROM fact_sales WHERE unit_price <= 0 OR quantity <= 0) AS invalid_sales,
            (
                SELECT count(*)
                FROM fact_sales f
                LEFT JOIN dim_date d USING (date_key)
                WHERE d.date_key IS NULL
            ) AS orphan_sales,
            (
                SELECT count(*)
                FROM fact_sales f
                LEFT JOIN dim_product p USING (stock_code)
                WHERE p.stock_code IS NULL
            ) AS orphan_products
        """
    ).df()
    quality.to_csv(DATA_PROCESSED / "data_quality.csv", index=False)

    monthly = frames["monthly_kpis"]
    rfm = frames["rfm_segments"]
    cohort = frames["cohort_retention"]
    product_country = frames["product_country"]
    latest = monthly.iloc[-2] if len(monthly) > 1 else monthly.iloc[-1]
    top_country = product_country[product_country["analysis_type"] == "country"].iloc[0]
    top_product = product_country[product_country["analysis_type"] == "product"].iloc[0]
    summary = {
        "total_revenue": round(float(frames["monthly_kpis"]["revenue"].sum()), 2),
        "orders": int(connection.execute("SELECT count(DISTINCT invoice_id) FROM fact_sales").fetchone()[0]),
        "customers": int(connection.execute("SELECT count(*) FROM dim_customer").fetchone()[0]),
        "latest_full_month": str(latest["month"]),
        "latest_full_month_revenue": round(float(latest["revenue"]), 2),
        "top_country": str(top_country["label"]),
        "top_country_revenue": round(float(top_country["revenue"]), 2),
        "top_product": str(top_product["label"]),
        "top_product_revenue": round(float(top_product["revenue"]), 2),
        "champions_revenue_share_pct": round(
            float(rfm.loc[rfm["segment"] == "Champions", "revenue_share_pct"].sum()),
            2,
        ),
        "month_1_retention_mean_pct": round(
            float(cohort.loc[cohort["month_index"] == 1, "retention_pct"].mean()),
            2,
        ),
    }
    (DATA_PROCESSED / "retail_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    connection.close()


if __name__ == "__main__":
    main()
