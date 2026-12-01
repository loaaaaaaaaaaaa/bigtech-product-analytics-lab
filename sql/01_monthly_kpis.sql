WITH monthly AS (
    SELECT
        d.month,
        SUM(f.revenue) AS revenue,
        COUNT(DISTINCT f.invoice_id) AS orders,
        COUNT(DISTINCT f.customer_id) AS purchasing_customers,
        SUM(f.quantity) AS units,
        SUM(f.revenue) / NULLIF(COUNT(DISTINCT f.invoice_id), 0) AS avg_order_value,
        SUM(f.revenue) / NULLIF(COUNT(DISTINCT f.customer_id), 0) AS revenue_per_customer
    FROM fact_sales f
    JOIN dim_date d USING (date_key)
    GROUP BY d.month
)
SELECT
    *,
    LAG(revenue) OVER (ORDER BY month) AS previous_month_revenue,
    ROUND(
        100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
        / NULLIF(LAG(revenue) OVER (ORDER BY month), 0),
        2
    ) AS revenue_mom_pct
FROM monthly
ORDER BY month;

