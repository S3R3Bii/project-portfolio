-- Equal-version retries are ignored; older arrivals cannot reverse a correction.
MERGE INTO fact_actual AS target
USING (
 SELECT line_id, version, period_id, entity_id, account_id, amount_cents, batch_id
 FROM v_quality WHERE rejection_reason IS NULL
 QUALIFY ROW_NUMBER() OVER (PARTITION BY line_id ORDER BY version DESC, batch_id DESC)=1
) AS source ON target.line_id=source.line_id
WHEN MATCHED AND source.version > target.version THEN UPDATE SET
 version=source.version, period_id=source.period_id, entity_id=source.entity_id,
 account_id=source.account_id, amount_cents=source.amount_cents, batch_id=source.batch_id
WHEN NOT MATCHED THEN INSERT (line_id, version, period_id, entity_id, account_id, amount_cents, batch_id)
VALUES (source.line_id, source.version, source.period_id, source.entity_id, source.account_id, source.amount_cents, source.batch_id);
