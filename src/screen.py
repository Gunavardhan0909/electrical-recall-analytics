"""Time-split classification benchmark. No notice IDs, family labels or remedy fields as features."""
import pandas as pd
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import average_precision_score
import math
LITERAL=r'\belectric(?:al|ally)?\b'
GLOSSARY=r'\b(?:electri\w*|electro\w*|batter(?:y|ies)|charg(?:e[rs]?|ing|ers|eable)|recharge\w*|cordless|power banks?|power strips?|lithium|led|e[- ]?bikes?|usb|volts?|power cord|overheat\w*|plug[- ]in|circuit\w*|shock|wired|wireless|ac adapt\w*)\b'
def metrics(y,p):
    y,p=np.asarray(y,bool),np.asarray(p,bool)
    tp=int(sum(y&p));n=int(sum(y));k=int(sum(p));z=1.96
    r=tp/n; den=1+z*z/n; center=(r+z*z/2/n)/den; d=z*math.sqrt(r*(1-r)/n+z*z/4/n**2)/den
    return dict(total=len(y),relevant=n,priority=k,hits=tp,missed=n-tp,extra=k-tp,other_correct=len(y)-n-k+tp,
                sensitivity=r,precision=tp/k if k else None,share=k/len(y),lo=max(0,center-d),hi=min(1,center+d))
def fit_model(text,y):
    model=make_pipeline(TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),min_df=2,sublinear_tf=True),
                        LogisticRegression(C=5,class_weight='balanced',solver='liblinear',random_state=71))
    return model.fit(text,y)
def screen(n):
    text=(n['product']+' '+n['heading']+' '+n['hazard']).str.lower()
    y=n.in_scope
    train=n.year==2023
    model=fit_model(text[train],y[train])
    s=n.loc[~train,['notice_id','year','in_scope']].copy()
    s['literal']=text[~train].str.contains(LITERAL).astype(int)
    s['glossary']=text[~train].str.contains(GLOSSARY).astype(int)
    s['score']=model.predict_proba(text[~train])[:,1].round(8)
    valid=s[s.year==2024];grid=[]
    for t in range(0,101):
        grid.append({'threshold':t/100,**metrics(valid.in_scope,valid.score>=t/100)})
    cut=max(r['threshold'] for r in grid if r['sensitivity']>=.95)
    s['model']=(s.score>=cut).astype(int)
    s['combined']=s[['glossary','model']].max(axis=1)
    s['full_text']=(text[~train]+' '+n.loc[~train,'description'].str.lower()).str.contains(GLOSSARY).astype(int)
    s['threshold']=cut
    results=[]
    for year,f in s.groupby('year'):
        for meth in ('literal','glossary','model','combined','full_text'):
            results.append(dict(year=year,method=meth,**metrics(f.in_scope,f[meth])))
    hold=s[s.year==2025]
    no_repeat=hold[~n.loc[hold.index,'product'].str.lower().isin(set(n[train]['product'].str.lower()))]
    detail={'cutoff':cut,'test_average_precision':average_precision_score(hold.in_scope,hold.score),
            'test_without_exact_train_name_matches':metrics(no_repeat.in_scope,no_repeat.combined)}
    return s.drop(columns=['year','in_scope']),pd.DataFrame(results),pd.DataFrame(grid),detail
