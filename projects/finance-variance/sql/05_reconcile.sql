-- Each zero is a necessary condition; Python separately recomputes the full result.
SELECT 'duplicate_actual_keys' AS check_name, COUNT(*)-COUNT(DISTINCT line_id) AS violations FROM fact_actual
UNION ALL SELECT 'orphan_actual_rows', COUNT(*) FROM fact_actual f
 LEFT JOIN dim_period p ON f.period_id=p.period_id
 LEFT JOIN dim_entity e ON f.entity_id=e.entity_id
 LEFT JOIN dim_account a ON f.account_id=a.account_id
 WHERE p.period_id IS NULL OR e.entity_id IS NULL OR a.account_id IS NULL
UNION ALL SELECT 'null_actual_amount', COUNT(*) FROM fact_actual WHERE amount_cents IS NULL
UNION ALL SELECT 'duplicate_budget_keys', COUNT(*) FROM (
 SELECT period_id,entity_id,account_id FROM fact_budget GROUP BY period_id,entity_id,account_id HAVING COUNT(*)>1
) duplicate_budget;
