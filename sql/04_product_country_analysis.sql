WITH product_sales AS (
    SELECT
        f.stock_code,
        p.description,
        SUM(f.revenue) AS revenue,
        SUM(f.quantity) AS units,
        COUNT(DISTINCT f.invoice_id) AS orders
    FROM fact_sales f
    LEFT JOIN dim_product p USING (stock_code)
    WHERE f.stock_code NOT IN (
        'POST', 'D', 'M', 'BANK CHARGES', 'AMAZONFEE', 'C2', 'CRUK', 'PADS', 'DOT'
    )
    GROUP BY f.stock_code, p.description
),
country_sales AS (
    SELECT
        country,
        SUM(revenue) AS revenue,
        COUNT(DISTINCT invoice_id) AS orders,
        COUNT(DISTINCT customer_id) AS customers,
        SUM(revenue) / NULLIF(COUNT(DISTINCT invoice_id), 0) AS avg_order_value
    FROM fact_sales
    GROUP BY country
)
SELECT 'product' AS analysis_type, stock_code AS entity, description AS label,
       revenue, units, orders, NULL AS customers, NULL AS avg_order_value
FROM product_sales
QUALIFY row_number() OVER (ORDER BY revenue DESC) <= 20
UNION ALL
SELECT 'country', country, country,
       revenue, NULL, orders, customers, avg_order_value
FROM country_sales
QUALIFY row_number() OVER (ORDER BY revenue DESC) <= 20
ORDER BY analysis_type, revenue DESC;

