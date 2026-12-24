"""Produce a review worksheet for one batch of CPSC CSV records. Never auto-close cases."""
import argparse,sqlite3,sys
from pathlib import Path
import pandas as pd
from build import clean
from screen import GLOSSARY,fit_model
def route(batch,training):
    rename={'Recall Number':'notice_id','Date':'published','Name of product':'product','Recall Heading':'heading',
            'Hazard Description':'hazard','Description':'description'}
    w=batch[list(rename)].copy().rename(columns=rename)
    for col in w:w[col]=w[col].map(clean)
    bad=w.notice_id.duplicated(keep=False)|~w.notice_id.str.fullmatch(r'\d{2}-\d{3}')|w.eq('').any(axis=1)
    dates=pd.to_datetime(w.published,format='%B %d, %Y',errors='coerce')
    bad=bad|dates.isna()
    rejected=w.loc[bad].copy()
    w=w.loc[~bad].copy()
    w['published']=dates[~bad].dt.strftime('%Y-%m-%d')
    w['week_start']=(dates[~bad]-pd.to_timedelta(dates[~bad].dt.weekday,unit='D')).dt.strftime('%Y-%m-%d')
    if w.empty:return w,rejected
    text=lambda df:(df['product']+' '+df.heading+' '+df.hazard).str.lower()
    model=fit_model(text(training),training.in_scope)
    w['score']=model.predict_proba(text(w))[:,1].round(8)
    w['full_text']=(text(w)+' '+w.description.str.lower()).str.contains(GLOSSARY).astype(int)
    w=w.sort_values(['week_start','full_text','score','published','notice_id'],ascending=[True,False,False,True,True])
    w['rank']=w.groupby('week_start').cumcount()+1
    w['status']='Pending human review'
    for col in ['reviewer','screened_at','override_reason','final_scope','prior_id','evidence','owner','due_date','verified_by']:w[col]=''
    return w,rejected
def safe_csv(df,path):
    for k in df.select_dtypes(include='object'):
        df[k]=df[k].map(lambda v:"'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v)
    df.to_csv(path,index=False)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--input',help='One complete batch in original CPSC recall listing format. Defaults to a historical training exercise.')
    p.add_argument('--out',type=Path,default=Path('practice'))
    args=p.parse_args()
    con=sqlite3.connect('file:data/quality.sqlite?mode=ro',uri=True)
    training=pd.read_sql_query('SELECT * FROM notice WHERE year=2023',con)
    data=pd.read_csv(args.input or 'snapshot/window.csv.gz',dtype=str,keep_default_na=False)
    if not args.input:
        dt=pd.to_datetime(data.Date,format='%B %d, %Y')
        data=data[dt.between('2025-07-21','2025-07-27')]
    queue,bad=route(data,training)
    known=set(x[0] for x in con.execute('select notice_id from notice'))
    con.close()
    queue['in_frozen_history']=queue.notice_id.isin(known)
    args.out.mkdir(parents=True,exist_ok=False)
    safe_csv(queue,args.out/'review.csv');safe_csv(bad,args.out/'quarantine.csv')
    print(len(queue),'pending review,',len(bad),'quarantined. Review urgent hazards separately before using any rank.')
if __name__=='__main__': main()
