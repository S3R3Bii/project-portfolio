-- Aggregate actuals before joining the monthly budget, then preserve missing coverage.
WITH actual AS (
 SELECT period_id, entity_id, account_id, SUM(amount_cents) AS actual_cents,
 COUNT(*) AS line_count FROM fact_actual GROUP BY period_id, entity_id, account_id
), spine AS (
 SELECT p.period_id, p.month_start, p.fiscal_year, p.quarter,
 e.entity_id, e.entity_name, a.account_id, a.account_name, a.account_type, a.polarity
 FROM dim_period p CROSS JOIN dim_entity e CROSS JOIN dim_account a
), comparison AS (
 SELECT s.*, b.budget_cents, a.actual_cents, a.line_count,
 CASE WHEN b.budget_cents IS NULL THEN 'missing_budget'
 WHEN a.actual_cents IS NULL THEN 'missing_actual' ELSE 'complete' END AS coverage,
 (a.actual_cents-b.budget_cents)*s.polarity AS favorable_cents
 FROM spine s
 LEFT JOIN fact_budget b ON s.period_id=b.period_id AND s.entity_id=b.entity_id AND s.account_id=b.account_id
 LEFT JOIN actual a ON s.period_id=a.period_id AND s.entity_id=a.entity_id AND s.account_id=a.account_id
)
SELECT *, favorable_cents*1.0/NULLIF(ABS(budget_cents),0) AS favorable_pct,
 SUM(favorable_cents) OVER (PARTITION BY fiscal_year,entity_id,account_id ORDER BY period_id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS ytd_favorable_cents,
 LAG(actual_cents) OVER (PARTITION BY entity_id,account_id ORDER BY period_id) AS prior_month_actual_cents,
 DENSE_RANK() OVER (PARTITION BY period_id ORDER BY favorable_cents ASC) AS adverse_rank
FROM comparison ORDER BY period_id,entity_id,account_id;
