"""The local run is proof of DuckDB execution, never a Snowflake receipt."""
import csv, hashlib, json, platform
from datetime import datetime, timezone
from pathlib import Path
import duckdb
from generate_data import generate
ROOT=Path(__file__).resolve().parents[1]
def sql(name): return (ROOT/'sql'/name).read_text(encoding='utf-8')
def read_csv(name):
    with (ROOT/'data'/name).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
def typed(rows):
    integers={'period_id','fiscal_year','quarter','polarity','budget_cents','version','amount_cents'}
    return [[None if v=='' else int(v) if k in integers else v for k,v in r.items()] for r in rows]
def insert(con,table,rows):
    if rows: con.executemany(f"INSERT INTO {table} VALUES ({','.join('?' for _ in rows[0])})",rows)
def initialize(con):
    con.execute(sql('01_schema.sql'))
    for table,file in [('dim_period','periods.csv'),('dim_entity','entities.csv'),('dim_account','accounts.csv'),('fact_budget','budget.csv')]:
        insert(con,table,typed(read_csv(file)))
def load(con,rows):
    con.execute('BEGIN TRANSACTION')
    try:
        con.execute('DELETE FROM stage_actual')
        insert(con,'stage_actual',rows)
        con.execute(sql('02_quality.sql'))
        # Detect changed payloads under an existing version, including cross-batch conflicts.
        conflict=con.execute("SELECT COUNT(*) FROM v_quality s JOIN fact_actual t ON s.line_id=t.line_id AND s.version=t.version WHERE s.rejection_reason IS NULL AND (s.period_id<>t.period_id OR s.entity_id<>t.entity_id OR s.account_id<>t.account_id OR s.amount_cents<>t.amount_cents)").fetchone()[0]
        if conflict: raise ValueError('Conflicting existing revision')
        con.execute(sql('03_merge.sql')); con.execute('COMMIT')
    except Exception:
        con.execute('ROLLBACK'); raise
    return con.execute('SELECT rejection_reason,COUNT(*) FROM v_quality WHERE rejection_reason IS NOT NULL GROUP BY rejection_reason ORDER BY rejection_reason').fetchall()
def digest(con):
    return hashlib.sha256(repr(con.execute('SELECT * FROM fact_actual ORDER BY line_id').fetchall()).encode()).hexdigest()
def rows_dict(con,query):
    cur=con.execute(query); cols=[d[0].lower() for d in cur.description]
    return [dict(zip(cols,row)) for row in cur.fetchall()]
def independent_oracle():
    # CSV dictionaries and integer arithmetic do not reuse the SQL aggregation.
    latest={}
    for r in read_csv('actual_events.csv'):
        if r['account_id'] not in {'REV','MAT','LAB','LOG','OVH'} or not r['amount_cents']: continue
        if r['line_id'] not in latest or int(r['version'])>int(latest[r['line_id']]['version']): latest[r['line_id']]=r
    sums={}
    for r in latest.values():
        key=(int(r['period_id']),r['entity_id'],r['account_id']); sums[key]=sums.get(key,0)+int(r['amount_cents'])
    plans={(int(r['period_id']),r['entity_id'],r['account_id']):int(r['budget_cents']) for r in read_csv('budget.csv')}
    return latest,sums,plans

def run():
    generate(); con=duckdb.connect(); initialize(con)
    events=typed(read_csv('actual_events.csv')); checks=[]
    def check(name,condition,detail):
        checks.append({'name':name,'passed':bool(condition),'detail':detail})
        if not condition: raise AssertionError(name)
    quarantine=load(con,events); first=digest(con)
    check('quarantine',dict(quarantine)=={'missing_amount':1,'unknown_account':1},dict(quarantine))
    load(con,events); check('exact_batch_replay',digest(con)==first,'Fact SHA-256 unchanged')
    load(con,typed(read_csv('older_replay.csv'))); check('older_revision_replay',digest(con)==first,'Version 2 retained')
    result=rows_dict(con,sql('04_variance.sql')); latest,actual,budget=independent_oracle()
    check('unique_transaction_grain',con.execute('SELECT COUNT(*) FROM fact_actual').fetchone()[0]==len(latest)==360,'360 unique journal lines')
    check('comparison_grain',len(result)==len(actual)==180,'12 months x 3 units x 5 accounts')
    check('full_cell_reconciliation',all(r['actual_cents']==actual[(r['period_id'],r['entity_id'],r['account_id'])] and r['budget_cents']==budget[(r['period_id'],r['entity_id'],r['account_id'])] for r in result),'All 180 cells independently match input CSVs')
    check('variance_sign',all(r['favorable_cents']==(r['actual_cents']-r['budget_cents'])*r['polarity'] for r in result),'Revenue gains positive; expense overruns negative')
    check('zero_budget',sum(r['favorable_pct'] is None for r in result)==1,'Percentage undefined at zero budget; dollar variance preserved')
    cumulative={}; prior={}; window_ok=True
    for r in result:
        key=(r['entity_id'],r['account_id']); cumulative[key]=cumulative.get(key,0)+r['favorable_cents']
        window_ok &= r['ytd_favorable_cents']==cumulative[key] and r['prior_month_actual_cents']==prior.get(key)
        prior[key]=r['actual_cents']
    check('window_values',window_ok,'YTD and LAG independently checked for every row')
    for name,count in con.execute(sql('05_reconcile.sql')).fetchall(): check(name,count==0,{'violations':count})
    # A missing fact must remain unknown instead of becoming a fictional zero.
    con.execute('BEGIN'); con.execute("DELETE FROM fact_actual WHERE period_id=202501 AND entity_id='IND' AND account_id='REV'")
    missing=rows_dict(con,sql('04_variance.sql'))
    check('missing_actual_is_null',any(r['coverage']=='missing_actual' and r['actual_cents'] is None and r['favorable_cents'] is None for r in missing),'Explicit missing_actual coverage')
    con.execute('ROLLBACK')
    con.execute('BEGIN'); con.execute("DELETE FROM fact_budget WHERE period_id=202501 AND entity_id='IND' AND account_id='REV'")
    missing_plan=rows_dict(con,sql('04_variance.sql'))
    check('missing_budget_is_null',any(r['coverage']=='missing_budget' and r['budget_cents'] is None and r['favorable_cents'] is None for r in missing_plan),'Absent plan is not zero budget')
    con.execute('ROLLBACK')
    invalid_period=['invalid-period',1,209901,'IND','REV',100,'test']
    invalid_entity=['invalid-entity',1,202501,'NOPE','REV',100,'test']
    q=load(con,[invalid_period,invalid_entity])
    check('invalid_dimensions_quarantine',dict(q)=={'unknown_entity':1,'unknown_period':1} and digest(con)==first,'Invalid dimension keys cannot enter facts')
    conflict=events[0].copy(); conflict[5]+=100
    try: load(con,[conflict]); rejected=False
    except ValueError: rejected=True
    check('cross_batch_conflict_rollback',rejected and digest(con)==first,'Same-version payload change fails atomically')
    new1=['conflict-new',1,202501,'IND','MAT',100,'test']; new2=new1.copy(); new2[5]=200
    q=load(con,[new1,new2]); check('same_batch_conflict_quarantine',q==[('conflicting_revision',2)] and digest(con)==first,'Ambiguous revisions never reach fact table')
    check('source_total_reconciles',sum(actual.values())==sum(r['actual_cents'] for r in result),'No join multiplication')
    now=datetime.now(timezone.utc).isoformat(); out=ROOT/'evidence'; out.mkdir(exist_ok=True)
    receipt={'executed_at':now,'engine':'DuckDB','engine_version':duckdb.__version__,'python_version':platform.python_version(),'snowflake_executed':False,'fact_sha256':first,'checks':checks,'summary':{'journal_lines':360,'comparison_cells':180,'rejected_events':2,'actual_operating_result_cents':sum(r['actual_cents']*r['polarity'] for r in result),'budget_operating_result_cents':sum(r['budget_cents']*r['polarity'] for r in result),'favorable_cents':sum(r['favorable_cents'] for r in result)},'source_hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for folder in ['data','sql','src'] for p in sorted((ROOT/folder).glob('*')) if p.is_file()}}
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    (out/f'local-run-{stamp}.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    (out/'latest-local-run.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    source={'name':'Synthetic finance ledger / DuckDB','type':'synthetic','provider':'DuckDB','executedAt':now,'sql':sql('04_variance.sql'),'tables':['dim_period','dim_entity','dim_account','fact_actual','fact_budget'],'files':['data/actual_events.csv','data/budget.csv'],'description':'Deterministic fictional USD ledger. Executed locally in DuckDB. The separate Snowsight receipt records matching Snowflake results. Calendar fiscal year 2025.','metricDefinitions':[{'label':'Favorable variance','definition':'(actual minus budget) multiplied by +1 for revenue and -1 for expenses. Positive improves operating result.'},{'label':'Operating result','definition':'Revenue less materials, labor, logistics and overhead. Simplified management P&L; excludes tax, interest and depreciation.'}],'evidenceFlow':[{'title':'Generate','detail':'python src/generate_data.py; deterministic synthetic scenario, no private records.'},{'title':'Load and reconcile','detail':'python src/pipeline.py; revision-aware MERGE with quarantine and full-cell independent reconciliation.'}]}
    for r in result:
        r['month_start']=str(r['month_start']); r['favorable_pct']=float(r['favorable_pct']) if r['favorable_pct'] is not None else None
    snapshot={'surface':'dashboard','title':'Finance variance review','generatedAt':now,'status':'synthetic','buildStatus':'creating','filters':[],'queries':{'variance':{'rows':result,'source':source},'quality':{'rows':[{'check':c['name'],'result':'Pass' if c['passed'] else 'Fail'} for c in checks],'source':{'name':'Local execution receipt','provider':'DuckDB','executedAt':now,'description':'Bounded finite checks for this synthetic fixture. This receipt covers local checks only; separate Snowflake controls are in evidence/snowflake-run.json.'}}}}
    (out/'reviewed-snapshot.json').write_text(json.dumps(snapshot,indent=2),encoding='utf-8')
    (out/'variance.csv').write_text('')
    with (out/'variance.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(result[0]));writer.writeheader();writer.writerows(result)
    print(json.dumps({'checks_passed':len(checks),**receipt['summary'],'snowflake_executed':False},indent=2))
    con.close(); return receipt
if __name__=='__main__': run()
