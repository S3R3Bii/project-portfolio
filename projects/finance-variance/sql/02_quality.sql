-- Quarantine invalid references and ambiguous revisions before choosing a winner.
CREATE OR REPLACE TEMPORARY VIEW v_quality AS
WITH versions AS (
 SELECT line_id, version, COUNT(DISTINCT CONCAT(CAST(period_id AS VARCHAR), '|', entity_id, '|', account_id, '|', CAST(amount_cents AS VARCHAR))) AS payloads
 FROM stage_actual GROUP BY line_id, version
)
SELECT s.*, CASE
 WHEN s.line_id IS NULL OR s.version IS NULL OR s.version < 1 THEN 'invalid_key'
 WHEN s.amount_cents IS NULL THEN 'missing_amount'
 WHEN p.period_id IS NULL THEN 'unknown_period'
 WHEN e.entity_id IS NULL THEN 'unknown_entity'
 WHEN a.account_id IS NULL THEN 'unknown_account'
 WHEN v.payloads > 1 THEN 'conflicting_revision'
 ELSE NULL END AS rejection_reason
FROM stage_actual s
LEFT JOIN dim_period p ON s.period_id=p.period_id
LEFT JOIN dim_entity e ON s.entity_id=e.entity_id
LEFT JOIN dim_account a ON s.account_id=a.account_id
LEFT JOIN versions v ON s.line_id=v.line_id AND s.version=v.version;
