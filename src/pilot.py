"""Paired cluster bootstrap. Illustrates sensitivity to which active weeks are observed."""
from pathlib import Path
import numpy as np
import pandas as pd
def pilot():
    folder=Path('analysis')
    w=pd.read_csv(folder/'weekly_order.csv').query("year==2025").copy()
    rng=np.random.default_rng(119)
    for method in ['fifo','rules','model','assisted']:
        w[method]=w['in_scope']*(w[method+'_rank']<=6)
    g=w.groupby('week_start')[['in_scope','fifo','rules','model','assisted']].sum()
    g['volume']=w.groupby('week_start').size()
    g['held']=g.in_scope-g.assisted
    g.to_csv(folder/'weekly_pilot.csv')
    rows=[]
    samples=rng.integers(0,len(g),size=(10000,len(g)))
    for base in ['fifo','rules','model']:
        delta=g.assisted-g[base]
        boot=delta.to_numpy()[samples].sum(axis=1)
        low,hi=np.percentile(boot,[2.5,97.5])
        rows.append([base,int(delta.sum()),int((delta>0).sum()),int((delta==0).sum()),int((delta<0).sum()),low,hi])
    pd.DataFrame(rows,columns='compared_with additional_hits weeks_better weeks_tied weeks_worse p025 p975'.split()).to_csv(folder/'paired_bootstrap.csv',index=False)
    w.query('in_scope==1 and assisted_rank>6').to_csv(folder/'deferred.csv',index=False)
    w.query('in_scope==1 and full_text==0').to_csv(folder/'rule_misses.csv',index=False)
    print('Worst weekly demand',g.volume.max(),'weeks over 6 slots',sum(g.volume>6),'relevant >6',sum(g.in_scope>6))
if __name__=='__main__':pilot()
