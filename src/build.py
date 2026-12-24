"""Run from project root with python src/build.py. Scoped data are review labels, not CPSC classifications."""
import sqlite3, re, html, json, os, sys, tempfile
from pathlib import Path
import pandas as pd
from freeze import check_snapshot
from screen import screen
D=Path('data');A=Path('analysis')
def check(ok,message):
    if not ok:raise ValueError(message)
def clean(t):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>',' ',str(t))).split())
def census():
    raw=pd.read_csv('snapshot/window.csv.gz',dtype=str,keep_default_na=False,encoding='utf-8-sig')
    dt=pd.to_datetime(raw.Date,format='%B %d, %Y',errors='raise')
    r=raw[dt.dt.year.between(2023,2025)].copy()
    profile=pd.DataFrame([dict(field=c,rows=len(r),blank=int(r[c].str.strip().eq('').sum()),unique=int(r[c].nunique()),
      cleaned_changes=int((r[c].map(clean)!=r[c]).sum()),max_len=int(r[c].str.len().max())) for c in r if c!="source_record"])
    r['source_record']=r.source_record.astype(int)
    r['published']=dt.loc[r.index].dt.strftime('%Y-%m-%d')
    r['year']=dt.loc[r.index].dt.year
    r=r.rename(columns={'Recall Number':'notice_id','Name of product':'product','Recall Heading':'heading',
                         'Hazard Description':'hazard','Description':'description','Units':'units_text',
                         'Incidents':'incident_text','Remedy':'remedy_text','Manufactured In':'origin'})
    review=pd.read_csv('config/scope_review.csv',keep_default_na=False,dtype=str)
    check(set(r.notice_id)==set(review.notice_id),'Scope review must match source IDs exactly')
    r=r.merge(review,on='notice_id',validate='1:1')
    check(r['product'].equals(r.product_check),'Review product names changed')
    check(r.notice_id.str.fullmatch(r'\d{2}-\d{3}').all(),'Bad ID')
    check(r.family.isin(['Outside','Home and climate','Personal electronics','Power and charging','Kitchen','Lighting','Toys and children','Mobility','Tools and equipment']).all(),'Unknown family')
    cols=['notice_id','published','year','product','heading','hazard','description','units_text','incident_text','remedy_text','origin','family','decision','source_record']
    n=r[cols].copy()
    for c in cols[3:11]:n[c]=n[c].map(clean)
    check(not n[['product','heading','hazard']].eq('').any().any(),'Incomplete key text')
    n['in_scope']=n.family.ne('Outside').astype(int)
    for key,pat in {'heat_fire':r'\b(?:fires?|overheat\w*|ignit\w*|thermal runaway)\b','shock':r'\b(?:shocks?|electrocut\w*)\b','ingestion':r'\b(?:ingest\w*|swallow\w*)\b'}.items():
        n[key]=n.hazard.str.contains(pat,case=False).astype(int)
    # Four detector warnings concern loss of alerting, not product ignition.
    n['alert_only']=(n.hazard.str.contains(r'not be alerted to a fire|fail to alert consumers of a fire',case=False)&n.heat_fire.eq(1)).astype(int)
    n['heat_fire']-=n.alert_only
    n['battery_ingestion']=(n.ingestion.eq(1)&n.hazard.str.contains('batter',case=False)).astype(int)
    n['followup']=n.heading.str.contains(r'\b(?:re[- ]?announc\w*|expands?|expanded|expansion)\b',case=False).astype(int)
    b=r[['notice_id','Remedy Type']].rename(columns={'Remedy Type':'action'})
    b['action']=b.action.str.split(',')
    b=b.explode('action');b.action=b.action.str.strip()
    b=b[b.action.ne('')].copy()
    return n,b,profile,len(raw)
def progress():
    rows=json.loads(Path('snapshot/progress.json').read_text(encoding='utf8'))
    check('November 23, 2026' in rows[0]['A'] and 'PRESS RELEASE NUMBER'==rows[2]['A'],'Unexpected workbook')
    records=[]
    for d in rows[3:]:
        date=pd.Timestamp('1899-12-30')+pd.Timedelta(days=int(d['D'])) if d['D'].isdigit() else pd.to_datetime(d['D'],format='%m/%d/%Y')
        records.append([d['A'].strip(),date.date().isoformat()]+[float(d[k]) if d.get(k) else None for k in 'EFGHIJKL']+['2026-11-23'])
    p=pd.DataFrame(records,columns='notice_id mpr_date affected at_factory at_distributor at_retail at_consumer corrected consumer_pct total_pct as_of'.split())
    return p
def insert(db,name,df):
    values=list(df.astype(object).where(df.notnull(),None).itertuples(index=False,name=None))
    db.executemany('INSERT INTO '+name+' ('+','.join(df.columns)+') VALUES ('+','.join('?'*len(df.columns))+')',values)
def build():
    source_rows=check_snapshot(); D.mkdir(exist_ok=True);A.mkdir(exist_ok=True)
    n,b,profile,raw=census()
    p=progress();links=pd.read_csv('config/links.csv')
    scores,bench,grid,detail=screen(n)
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        path=Path(tmp)/'quality.sqlite'
        db=sqlite3.connect(path)
        db.executescript(Path('sql/01_schema.sql').read_text())
        with db:
            for table,frame in [('family',n[['family']].drop_duplicates()),('notice',n),('remedy',b),('progress',p),('revision',links),('score',scores)]:
                insert(db,table,frame)
        db.executescript(Path('sql/02_views.sql').read_text())
        db.executescript(Path('sql/03_pilot.sql').read_text())
        q=lambda s:pd.read_sql_query(s,db)
        one=lambda s:db.execute(s).fetchone()[0]
        checks={
        'source rows per manifest':(source_rows,10196),'calendar window':(len(n),1050),'unique scope labels':(n.notice_id.nunique(),1050),
        'database integrity':(one('PRAGMA integrity_check'),'ok'),'foreign key violations':(len(db.execute('PRAGMA foreign_key_check').fetchall()),0),
        'row migration':(one('SELECT count(*) FROM notice'),len(n)),
        'remedy bridge':(one('SELECT count(*) FROM remedy'),len(b)),
        'missing remedy codes':(one('SELECT count(*) FROM notice WHERE notice_id NOT IN (SELECT notice_id FROM remedy)'),3),
        'progress rows':(len(p),35),
        'incorrect link directions':(one('SELECT count(*) FROM revision r JOIN notice a ON a.notice_id=r.earlier_id JOIN notice z ON z.notice_id=r.notice_id WHERE a.published>=z.published OR a.in_scope*z.in_scope=0 OR z.followup=0'),0),
        'matched correction count gaps':(one('SELECT count(*) FROM mpr_match WHERE count_gap<>0'),0),
        'score coverage':(len(scores),int((n.year!=2023).sum())),
        'scope total':(one('SELECT sum(notices) FROM pareto'),int(n.in_scope.sum())),
        'signal total':(one('SELECT sum(heat_fire) FROM pareto'),int((n.in_scope*n.heat_fire).sum())),
        'test misses':(one("SELECT count(*) FROM review_queue WHERE year=2025 AND outcome='Miss'"),int(bench.query("year==2025 and method=='combined'").missed.iloc[0]))}
        qa=pd.DataFrame([[k,str(a),str(e),'PASS' if a==e else 'FAIL'] for k,(a,e) in checks.items()],columns=['check','observed','expected','status'])
        check(qa.status.eq('PASS').all(),qa.to_string())
        views={v:q('SELECT * FROM '+v) for v in ('weekly_order','capacity_curve','annual','pareto','mpr_match','review_queue','coverage','scoped')}
        views['test_exceptions']=q("SELECT * FROM review_queue WHERE year=2025 AND outcome IN ('Miss','Extra') ORDER BY outcome DESC,score DESC")
        views['revision_queue']=q("SELECT notice_id,published,product,link_type,linked_group FROM scoped WHERE followup=1")
        views['remedy_mix']=q("SELECT action,count(*) AS notices FROM scoped JOIN remedy USING(notice_id) GROUP BY action ORDER BY notices DESC")
        views['profile']=profile;views['validation_grid']=grid;views['benchmark']=bench;views['qa']=qa
        db.close()
        os.replace(path,D/'quality.sqlite')
    n.to_parquet(D/'notices.parquet',index=False)
    n.to_csv(D/'notices.csv',index=False);b.to_csv(D/'remedies.csv',index=False)
    for k,v in views.items():v.to_csv(A/(k+'.csv'),index=False)
    detail.update(dict(raw=source_rows,window=len(n),reviewed=int(n.in_scope.sum()),mixed=int((n.decision=='component or mixed').sum()),tests=len(qa)))
    (A/'run.json').write_text(json.dumps(detail,indent=2,default=float))
    print((A/'run.json').read_text())
    for k in ['annual','pareto','coverage','benchmark','revision_queue']:print(views[k].to_string(index=False))
if __name__=='__main__':build()
