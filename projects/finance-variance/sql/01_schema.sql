-- Separate transaction and planning grains prevent budget multiplication on joins.
CREATE TABLE dim_period (period_id INTEGER PRIMARY KEY, month_start DATE, fiscal_year INTEGER, quarter INTEGER);
CREATE TABLE dim_entity (entity_id VARCHAR PRIMARY KEY, entity_name VARCHAR);
CREATE TABLE dim_account (account_id VARCHAR PRIMARY KEY, account_name VARCHAR, account_type VARCHAR, polarity INTEGER);
CREATE TABLE fact_budget (period_id INTEGER, entity_id VARCHAR, account_id VARCHAR, budget_cents BIGINT, PRIMARY KEY(period_id, entity_id, account_id));
CREATE TABLE fact_actual (line_id VARCHAR PRIMARY KEY, version INTEGER, period_id INTEGER, entity_id VARCHAR, account_id VARCHAR, amount_cents BIGINT, batch_id VARCHAR);
CREATE TABLE stage_actual (line_id VARCHAR, version INTEGER, period_id INTEGER, entity_id VARCHAR, account_id VARCHAR, amount_cents BIGINT, batch_id VARCHAR);
