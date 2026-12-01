SELECT
    variant,
    COUNT(*) AS users,
    AVG(retention_1) AS retention_1_rate,
    AVG(retention_7) AS retention_7_rate,
    AVG(sum_gamerounds) AS avg_game_rounds,
    MEDIAN(sum_gamerounds) AS median_game_rounds,
    quantile_cont(sum_gamerounds, 0.95) AS p95_game_rounds,
    MAX(sum_gamerounds) AS max_game_rounds,
    AVG(CASE WHEN sum_gamerounds >= 1000 THEN 1 ELSE 0 END) AS extreme_user_rate
FROM experiment_users
GROUP BY variant
ORDER BY variant;

