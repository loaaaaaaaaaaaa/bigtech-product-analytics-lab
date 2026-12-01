WITH customer_first_purchase AS (
    SELECT
        customer_id,
        date_trunc('month', min(invoice_datetime)) AS cohort_month
    FROM fact_sales
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
),
monthly_activity AS (
    SELECT DISTINCT
        customer_id,
        date_trunc('month', invoice_datetime) AS activity_month
    FROM fact_sales
    WHERE customer_id IS NOT NULL
),
cohort_activity AS (
    SELECT
        f.customer_id,
        f.cohort_month,
        a.activity_month,
        date_diff('month', f.cohort_month, a.activity_month) AS month_index
    FROM customer_first_purchase f
    JOIN monthly_activity a USING (customer_id)
),
cohort_size AS (
    SELECT
        cohort_month,
        COUNT(*) AS cohort_customers
    FROM customer_first_purchase
    GROUP BY cohort_month
)
SELECT
    CAST(c.cohort_month AS DATE) AS cohort_month,
    s.cohort_customers,
    c.month_index,
    COUNT(DISTINCT c.customer_id) AS active_customers,
    ROUND(100.0 * COUNT(DISTINCT c.customer_id) / s.cohort_customers, 2) AS retention_pct
FROM cohort_activity c
JOIN cohort_size s USING (cohort_month)
WHERE c.month_index BETWEEN 0 AND 12
GROUP BY c.cohort_month, s.cohort_customers, c.month_index
ORDER BY cohort_month, month_index;

