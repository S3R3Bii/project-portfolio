"""Offline synthetic subscription activity, monthly cohorts and reconciliation."""
from pathlib import Path
import random
import duckdb
rng = random.Random(141)
db = duckdb.connect()
db.execute("CREATE TABLE raw_events(event_id INT,account INT,month_id INT,kind VARCHAR,ingested INT)")
db.execute("CREATE TABLE cutoff AS SELECT 6 AS closed_month")
rows,first,active = [],{},set()
for account in range(1,1001):
    c = rng.randint(1,6)
    first[account] = c
    rows.append((len(rows),account,c,'signup',1))
    for m in range(c+1,7):
        if rng.random() < .84**(m-c):
            rows.append((len(rows),account,m,'active',1))
            active.add((account,m))
rows.extend([(*row[:4],2) for row in rows[:25]])
db.executemany("INSERT INTO raw_events VALUES (?,?,?,?,?)",rows)
db.execute(Path('retention.sql').read_text())
def verify():
    checks = [
        'SELECT count(*)-count(DISTINCT event_id) FROM events',
        "SELECT count(*) FROM events WHERE account IS NULL OR month_id IS NULL OR kind IS NULL OR kind NOT IN ('active','signup')",
        "SELECT count(*) FROM (SELECT account FROM events GROUP BY account HAVING count(*) FILTER (WHERE kind='signup')<>1)",
        'SELECT count(*) FROM cohorts WHERE retained>eligible_users OR cohort+age>6 OR eligible_users<=0',
        "SELECT count(*) FROM events a JOIN events b USING(account) WHERE a.kind='active' AND b.kind='signup' AND a.month_id<b.month_id"
    ]
    for sql in checks:
        if db.sql(sql).fetchall()[0][0]:
            raise ValueError(sql)
    for age,actual,eligible,rate in db.sql('SELECT * FROM kpi').fetchall():
        users=[k for k,c in first.items() if c+age<=6]
        assert len(users)==eligible and sum((k,first[k]+age) in active for k in users)==actual
        assert abs(rate-actual/eligible)<1e-12
verify()
db.execute("BEGIN")
db.execute("INSERT INTO raw_events VALUES (99999,1,1,'signup',5)")
try:
    verify()
except ValueError:
    pass
else:
    raise AssertionError("Duplicate signup passed")
finally:
    db.execute("ROLLBACK")
verify()
for table in ['cohorts','kpi']:
    db.execute(f"COPY (SELECT * FROM {table} ORDER BY ALL) TO '{table}.csv' (HEADER)")
data=db.sql('SELECT * FROM kpi ORDER BY age').fetchall()
assert len(data)==3
svg="""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 365" font-family="Arial,sans-serif">
<rect width="960" height="365" fill="#0a2337" rx="16"/><g fill="white" font-size="24">
<text x="38" y="58" font-size="33" font-weight="bold">Retention by completed month</text>
<text x="38" y="98" fill="#bad4de">Synthetic subscriptions · only accounts with full follow-up</text>"""
for m,a,e,r in data:
    y=94+72*m
    svg+=f'<text x="38" y="{y}">Month {m}</text><path d="M167 {y-8}h495" stroke="#294756" stroke-width="32"/><path d="M167 {y-8}h{495*r}" stroke="#73e5cd" stroke-width="32"/><text x="687" y="{y}">{r:.1%}  ({a}/{e})</text>'
Path("retention.svg").write_text(svg+'</g></svg>\n')
