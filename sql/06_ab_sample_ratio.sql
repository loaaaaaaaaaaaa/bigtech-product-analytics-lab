WITH observed AS (
    SELECT
        variant,
        COUNT(*) AS users
    FROM experiment_users
    GROUP BY variant
)
SELECT
    variant,
    users,
    SUM(users) OVER () AS total_users,
    ROUND(100.0 * users / SUM(users) OVER (), 2) AS observed_pct,
    ROUND(100.0 / COUNT(*) OVER (), 2) AS expected_pct
FROM observed
ORDER BY variant;

