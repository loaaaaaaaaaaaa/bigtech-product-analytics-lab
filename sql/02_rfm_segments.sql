WITH as_of AS (
    SELECT max(invoice_datetime) + INTERVAL 1 DAY AS snapshot_at
    FROM fact_sales
),
customer_value AS (
    SELECT
        f.customer_id,
        date_diff('day', max(f.invoice_datetime), any_value(a.snapshot_at)) AS recency_days,
        COUNT(DISTINCT f.invoice_id) AS frequency,
        SUM(f.revenue) AS monetary
    FROM fact_sales f
    CROSS JOIN as_of a
    GROUP BY f.customer_id
),
scored AS (
    SELECT
        *,
        6 - NTILE(5) OVER (ORDER BY recency_days) AS r_score,
        NTILE(5) OVER (ORDER BY frequency) AS f_score,
        NTILE(5) OVER (ORDER BY monetary) AS m_score
    FROM customer_value
),
segmented AS (
    SELECT
        *,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal'
            WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
            WHEN r_score = 1 AND f_score <= 2 THEN 'Lost'
            WHEN r_score >= 4 AND f_score <= 2 THEN 'New / Promising'
            ELSE 'Needs Attention'
        END AS segment
    FROM scored
)
SELECT
    segment,
    COUNT(*) AS customers,
    ROUND(SUM(monetary), 2) AS revenue,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS customer_share_pct,
    ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 2) AS revenue_share_pct,
    ROUND(AVG(recency_days), 1) AS avg_recency_days,
    ROUND(AVG(frequency), 1) AS avg_frequency,
    ROUND(AVG(monetary), 2) AS avg_monetary
FROM segmented
GROUP BY segment
ORDER BY revenue DESC;

