"""Build a small star schema in DuckDB from prepared data files."""

from __future__ import annotations

import duckdb

from src.config import DATA_PROCESSED, DB_PATH, TRANSACTIONS_PATH, ensure_directories


def main() -> None:
    ensure_directories()
    if DB_PATH.exists():
        DB_PATH.unlink()
    connection = duckdb.connect(str(DB_PATH))
    transactions = TRANSACTIONS_PATH.as_posix()
    cookie_path = (DATA_PROCESSED / "cookie_cats_clean.csv").as_posix()

    connection.execute(
        f"CREATE VIEW raw_transactions AS SELECT * FROM read_parquet('{transactions}')"
    )
    connection.execute(
        """
        CREATE TABLE dim_date AS
        SELECT
            CAST(strftime(invoice_date, '%Y%m%d') AS INTEGER) AS date_key,
            invoice_date AS date,
            year,
            month,
            week,
            dayofweek(invoice_date) AS weekday,
            CASE WHEN dayofweek(invoice_date) IN (0, 6) THEN 1 ELSE 0 END AS is_weekend
        FROM (SELECT DISTINCT invoice_date, year, month, week FROM raw_transactions)
        """
    )
    connection.execute(
        """
        CREATE TABLE dim_customer AS
        SELECT
            customer_id,
            arg_max(country, invoice_datetime) AS country,
            min(invoice_datetime) AS first_seen_at,
            max(invoice_datetime) AS last_seen_at
        FROM raw_transactions
        WHERE customer_id IS NOT NULL
        GROUP BY customer_id
        """
    )
    connection.execute(
        """
        CREATE TABLE dim_product AS
        SELECT
            stock_code,
            arg_max(description, invoice_datetime) AS description,
            min(unit_price) AS min_unit_price,
            max(unit_price) AS max_unit_price
        FROM raw_transactions
        WHERE is_valid_sale
        GROUP BY stock_code
        """
    )
    connection.execute(
        """
        CREATE TABLE fact_sales AS
        SELECT
            row_number() OVER (ORDER BY invoice_datetime, invoice_id, stock_code) AS sale_line_id,
            invoice_id,
            CAST(strftime(invoice_date, '%Y%m%d') AS INTEGER) AS date_key,
            invoice_datetime,
            customer_id,
            stock_code,
            quantity,
            unit_price,
            revenue,
            country
        FROM raw_transactions
        WHERE is_valid_sale
        """
    )
    connection.execute(
        """
        CREATE TABLE fact_returns AS
        SELECT
            row_number() OVER (ORDER BY invoice_datetime, invoice_id, stock_code) AS return_line_id,
            invoice_id,
            CAST(strftime(invoice_date, '%Y%m%d') AS INTEGER) AS date_key,
            invoice_datetime,
            customer_id,
            stock_code,
            quantity,
            unit_price,
            abs(revenue) AS return_value,
            country,
            is_cancelled
        FROM raw_transactions
        WHERE is_return AND NOT is_adjustment
        """
    )
    connection.execute(
        f"""
        CREATE TABLE experiment_users AS
        SELECT
            userid,
            version,
            variant,
            sum_gamerounds,
            retention_1,
            retention_7
        FROM read_csv_auto('{cookie_path}', header=true)
        """
    )

    validation = connection.execute(
        """
        SELECT
            (SELECT count(*) FROM fact_sales) AS sales_rows,
            (SELECT count(DISTINCT invoice_id) FROM fact_sales) AS orders,
            (SELECT count(*) FROM dim_customer) AS customers,
            (SELECT count(*) FROM dim_product) AS products,
            (SELECT count(*) FROM experiment_users) AS experiment_users,
            (SELECT count(*) FROM fact_sales f LEFT JOIN dim_date d USING (date_key) WHERE d.date_key IS NULL) AS orphan_sales
        """
    ).fetchone()
    print(
        "Database built:",
        {
            "sales_rows": validation[0],
            "orders": validation[1],
            "customers": validation[2],
            "products": validation[3],
            "experiment_users": validation[4],
            "orphan_sales": validation[5],
        },
    )
    connection.close()


if __name__ == "__main__":
    main()
