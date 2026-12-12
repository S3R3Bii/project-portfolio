-- One eligible sign-up per account. Replayed records count once.
CREATE VIEW events AS
SELECT * EXCLUDE (ingested)
FROM raw_events
QUALIFY row_number() OVER (PARTITION BY event_id ORDER BY ingested DESC) = 1;

CREATE VIEW cohorts AS
WITH first_signup AS (
  SELECT account, min(month_id) AS cohort
  FROM events WHERE kind = 'signup' GROUP BY account
), activity AS (
  SELECT DISTINCT account, month_id FROM events WHERE kind = 'active'
), eligible AS (
  SELECT s.*, offset_month AS age
  FROM first_signup s CROSS JOIN range(1, 4) AS ages(offset_month)
  WHERE cohort + offset_month <= (SELECT closed_month FROM cutoff)
), counts AS (
  SELECT cohort, age, count(*) AS eligible_users, count(a.account) AS retained
  FROM eligible e LEFT JOIN activity a
    ON e.account = a.account AND e.cohort + e.age = a.month_id
  GROUP BY cohort, age
)
SELECT *, retained::DOUBLE / eligible_users AS rate FROM counts;

CREATE VIEW kpi AS
WITH totals AS (
  SELECT age, sum(retained)::BIGINT AS active, sum(eligible_users)::BIGINT AS eligible
  FROM cohorts GROUP BY age
)
SELECT *, active::DOUBLE/eligible AS retention FROM totals ORDER BY age;
