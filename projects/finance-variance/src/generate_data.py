"""Deterministic fixtures: seasonal plan, cost pressure, corrections and rejected rows."""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ENTITIES=[('IND','Industrial'),('HLT','Health systems'),('CON','Consumer')]
ACCOUNTS=[('REV','Revenue','revenue',1),('MAT','Materials','expense',-1),('LAB','Labor','expense',-1),('LOG','Logistics','expense',-1),('OVH','Overhead','expense',-1)]
def write_csv(name, fields, rows):
    path=ROOT/'data'/name; path.parent.mkdir(exist_ok=True)
    with path.open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f); writer.writerow(fields); writer.writerows(rows)
def generate():
    write_csv('periods.csv',['period_id','month_start','fiscal_year','quarter'],[(202500+m,f'2025-{m:02}-01',2025,(m-1)//3+1) for m in range(1,13)])
    write_csv('entities.csv',['entity_id','entity_name'],ENTITIES)
    write_csv('accounts.csv',['account_id','account_name','account_type','polarity'],ACCOUNTS)
    budget=[]; actual=[]
    # Multipliers define a transparent test scenario, not fitted business estimates.
    for m in range(1,13):
        for ei,(entity,_) in enumerate(ENTITIES):
            revenue=(180000+ei*25000+m*4000)*100
            for ai,(account,*_) in enumerate(ACCOUNTS):
                plan=revenue if ai==0 else revenue*[0,38,24,7,11][ai]//100
                if m==4 and entity=='CON' and account=='OVH': plan=0
                delta=((m+ei*3+ai)%7-3)*70
                if account=='MAT' and entity=='IND' and m>=7: delta+=950
                value=plan*(10000+delta)//10000
                if plan==0: value=420000
                budget.append([202500+m,entity,account,plan])
                first=value*61//100
                for part,amount in enumerate([first,value-first],1):
                    actual.append([f'{m:02}-{entity}-{account}-{part}',1,202500+m,entity,account,amount,'initial'])
    duplicate=actual[4].copy()
    correction=next(row.copy() for row in actual if row[0]=='09-IND-MAT-1')
    correction[1]=2; correction[5]+=500000; correction[6]='revision'
    bad=[['bad-account',1,202509,'IND','XXX',10000,'invalid'],['bad-null',1,202509,'IND','LAB',None,'invalid']]
    write_csv('budget.csv',['period_id','entity_id','account_id','budget_cents'],budget)
    fields=['line_id','version','period_id','entity_id','account_id','amount_cents','batch_id']
    write_csv('actual_events.csv',fields,actual+[duplicate,correction]+bad)
    write_csv('older_replay.csv',fields,[next(row for row in actual if row[0]==correction[0])])
if __name__=='__main__': generate()
