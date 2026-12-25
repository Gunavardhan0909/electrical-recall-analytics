"""Build a self-contained Power BI project. Refresh uses embedded data by default."""
import json,sqlite3,gzip,base64,hashlib,uuid
from pathlib import Path
import pandas as pd
def save(p,obj):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def schema(s,v='1.0.0'):
    return {'$schema':f'https://developer.microsoft.com/json-schemas/fabric/{s}/{v}/schema.json'}
def definition(s,v='2.0.0'):
    return schema('item/report/definition/'+s,v)
def key(s):return hashlib.sha256(s.encode()).hexdigest()[:20]
def lit(x):return {'expr':{'Literal':{'Value':x}}}
def qstr(x):return lit("'"+x.replace("'","''")+"'")
def project():
    c=sqlite3.connect('data/quality.sqlite')
    def q(sql):return pd.read_sql_query(sql,c)
    tables={
    'Notices':q("""SELECT notice_id AS ID,year AS Year,published AS Published,product AS Product,
    family AS Family,in_scope AS Relevant,heat_fire AS Thermal,battery_ingestion AS Battery,shock AS Shock,
    followup AS Revision,decision AS Basis FROM notice"""),
    'Pilot':q("""SELECT notice_id AS ID,week_start AS Week,in_scope AS Target,
    fifo_rank AS FIFOposition,rules_rank AS RulePosition,assisted_rank AS AssistedPosition,
    full_text AS Keyword,score AS Score,CASE WHEN assisted_rank<=6 THEN 'First review'
    WHEN in_scope=1 THEN 'Relevant overflow' ELSE 'Other overflow' END AS Routing FROM weekly_order WHERE year=2025"""),
    'Curve':q("""SELECT k AS Slots,used_slots AS Reviews,fifo_hits AS ByDate,rules_hits AS ByRules,
    assisted_hits AS Assisted,heat_deferred AS ThermalOverflow,relevant_deferred AS Overflow FROM capacity_curve WHERE year=2025"""),
    'Progress':q("""SELECT notice_id AS ID,affected AS Affected,corrected AS Corrected,
    consumer_pct AS ConsumerRate,total_pct AS ReportedRate FROM mpr_match WHERE match_state='Matched'"""),
    'Actions':q('SELECT notice_id AS ID,action AS Remedy FROM remedy JOIN scoped USING(notice_id)'),
    'Updates':q('SELECT notice_id AS ID,earlier_id AS Prior,link_type AS Change,evidence AS Evidence FROM revision')}
    c.close()
    measures={
    'Notices':{'All releases':'COUNTROWS(Notices)','In scope':'SUM(Notices[Relevant])',
     'Heat or fire':'CALCULATE([In scope],Notices[Thermal]=1)','Battery ingestion':'CALCULATE([In scope],Notices[Battery]=1)',
     'Shock mentions':'CALCULATE([In scope],Notices[Shock]=1)','Update cues':'CALCULATE([In scope],Notices[Revision]=1)'},
    'Pilot':{'Eligible in 2025':'SUM(Pilot[Target])','FIFO hits':'CALCULATE([Eligible in 2025],Pilot[FIFOposition]<=6)',
    'Rules hits':'CALCULATE([Eligible in 2025],Pilot[RulePosition]<=6)','Assisted hits':'CALCULATE([Eligible in 2025],Pilot[AssistedPosition]<=6)',
    'Deferred':'[Eligible in 2025]-[Assisted hits]','Reviews used':'CALCULATE(COUNTROWS(Pilot),Pilot[AssistedPosition]<=6)'},
    'Curve':{'By date':'MAX(Curve[ByDate])','By glossary':'MAX(Curve[ByRules])','By glossary and score':'MAX(Curve[Assisted])',
    'Deferred cases':'MAX(Curve[Overflow])','Heat deferred':'MAX(Curve[ThermalOverflow])','Review count':'MAX(Curve[Reviews])'},
    'Progress':{'Matched records':'COUNTROWS(Progress)','With a rate':'COUNT(Progress[ReportedRate])','With counts':'COUNT(Progress[Corrected])',
    'Rate coverage':'DIVIDE([With a rate],[In scope])','Total share':'MAX(Progress[ReportedRate])','Consumer share':'MAX(Progress[ConsumerRate])'},
    'Actions':{'Notices by action':'DISTINCTCOUNT(Actions[ID])'},'Updates':{'Linked revisions':'COUNTROWS(Updates)'}}
    # A total across independent scenarios or unrelated remedy denominators is meaningless.
    for label, expr in list(measures['Curve'].items()):
        measures['Curve'][label] = f"IF(HASONEVALUE(Curve[Slots]), {expr})"
    for label in ('Total share', 'Consumer share'):
        expr = measures['Progress'][label]
        measures['Progress'][label] = f"IF(HASONEVALUE(Progress[ID]), {expr})"
    measures['Curve'].update({
        'Scenario coverage': (
            "VAR Population = CALCULATE([Eligible in 2025], REMOVEFILTERS()) "
            "RETURN DIVIDE([By glossary and score], Population)"
        ),
        'Minimum slots at 95%': (
            "VAR Population = CALCULATE([Eligible in 2025], REMOVEFILTERS()) "
            "RETURN IF(Population > 0, MINX(FILTER(ALL(Curve), "
            "DIVIDE(Curve[Assisted], Population) >= 0.95), Curve[Slots]))"
        ),
        'Marginal hit share': (
            "VAR SlotCount = SELECTEDVALUE(Curve[Slots]) "
            "VAR PriorSlot = FILTER(ALL(Curve), Curve[Slots] = SlotCount - 1) "
            "VAR ExtraHits = [By glossary and score] - MAXX(PriorSlot, Curve[Assisted]) "
            "VAR ExtraReviews = [Review count] - MAXX(PriorSlot, Curve[Reviews]) "
            "RETURN IF(SlotCount > 1 && COUNTROWS(PriorSlot) = 1 && ExtraReviews > 0, "
            "DIVIDE(ExtraHits, ExtraReviews))"
        ),
    })
    data={name:json.loads(t.to_json(orient='records',force_ascii=False,double_precision=12)) for name,t in tables.items()}
    save(Path('data/bi_snapshot.json'),data)
    pb=Path('PowerBI');sm=pb/'Recall.SemanticModel';rr=pb/'Recall.Report';root=rr/'definition'
    save(pb/'Recall.pbip',{**schema('pbip/pbipProperties'),'version':'1.0','artifacts':[{'report':{'path':rr.name}}],'settings':{'enableAutoRecovery':True}})
    save(rr/'definition.pbir',{**schema('item/report/definitionProperties','2.0.0'),'version':'4.0','datasetReference':{'byPath':{'path':'../'+sm.name}}})
    save(sm/'definition.pbism',{**schema('item/semanticModel/definitionProperties'),'version':'1.0','settings':{}})
    save(root/'version.json',{**definition('versionMetadata','1.0.0'),'version':'2.0.0'})
    save(root/'report.json',{**definition('report','2.1.0'),'themeCollection':{'baseTheme':{'name':'CY24SU10','reportVersionAtImport':'5.59','type':'SharedResources'}}})
    rel=[dict(name=str(uuid.uuid5(uuid.NAMESPACE_URL,'Recall/'+n)),fromTable=n,fromColumn='ID',toTable='Notices',toColumn='ID',crossFilteringBehavior='oneDirection') for n in ('Progress','Actions','Updates','Pilot')]
    model={'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','sourceQueryCulture':'en-US','tables':[],'relationships':rel}
    dax=[]
    for name,t in tables.items():
        payload=base64.b64encode(gzip.compress(json.dumps(data[name],separators=(',',':')).encode(),mtime=0)).decode()
        chunks=','.join('"'+payload[i:i+15000]+'"' for i in range(0,len(payload),15000))
        cols=[];types=[]
        for k in t:
            typ='int64' if t[k].dtype.kind in 'iu' or k in ['Affected','Corrected'] else 'double' if t[k].dtype.kind=='f' else 'string'
            mtype={'int64':'Int64.Type','double':'type number','string':'type text'}[typ]
            cols.append(dict(name=k,sourceColumn=k,dataType=typ,summarizeBy='none'))
            types.append('{"'+k+'", '+mtype+'}')
        expr=['let','  Data = Text.Combine({'+chunks+'}),','  Rows = Json.Document(Binary.Decompress(Binary.FromText(Data, BinaryEncoding.Base64), Compression.GZip)),','  Typed = Table.TransformColumnTypes(Table.FromRecords(Rows), {'+', '.join(types)+'}, "en-US")','in','  Typed']
        ms=[dict(name=m,expression=v,formatString='0.0%' if 'share' in m or 'coverage' in m else '#,0') for m,v in measures[name].items()]
        dax.extend([f"MEASURE '{name}'[{m}] = {v}" for m,v in measures[name].items()])
        model['tables'].append(dict(name=name,columns=cols,measures=ms,partitions=[dict(name=name,mode='import',source={'type':'m','expression':expr})]))
    save(sm/'model.bim',dict(name='Recall',compatibilityLevel=1600,model=model))
    (pb/'Measures.dax').write_text('DEFINE\n    '+'\n    '.join(dax)+'\nEVALUATE ROW("Scoped", [In scope], "Routed", [Assisted hits])\n')
    def field(ref):
        table,k=ref.split('.')
        kind='Measure' if k in measures[table] else 'Column'
        assert kind=='Measure' or k in tables[table],ref
        return {kind:{'Expression':{'SourceRef':{'Entity':table}},'Property':k}}
    def project_field(ref):
        return {'field':field(ref),'queryRef':ref,'nativeQueryRef':ref.split('.')[1]}
    pages=[]
    def page(name):
        nonlocal pid,seq
        pid=key(name);pages.append(pid);seq=0
        save(root/'pages'/pid/'page.json',{**definition('page'),'name':pid,'displayName':name,'displayOption':'FitToPage','width':1280,'height':720})
    def visual(typ,x,y,w,h,title,fields,sort=None):
        nonlocal seq
        seq+=1
        vid=key(pid+'-'+str(seq))
        query={'queryState':{k:{'projections':[project_field(r) for r in refs]} for k,refs in fields.items()}}
        if sort:query['sortDefinition']={'sort':[{'field':field(sort[0]),'direction':sort[1]}]}
        obj={'background':[{'properties':{'show':lit('true'),'transparency':lit('0D'),'color':{'solid':{'color':qstr('#EDF5F5' if typ=='card' else '#F8FAFC')}}}}]}
        if title:obj['title']=[{'properties':{'show':lit('true'),'text':qstr(title),'fontSize':lit('12D'),'fontColor':{'solid':{'color':qstr('#17344B')}}}}]
        v={'visualType':typ,'query':query,'visualContainerObjects':obj}
        save(root/'pages'/pid/'visuals'/vid/'visual.json',{**definition('visualContainer','2.1.0'),'name':vid,'position':dict(x=x,y=y,width=w,height=h,z=seq*1000,tabOrder=seq*1000),'visual':v})
    def cards(*refs):
        for j,r in enumerate(refs):visual('card',20+312*j,16,302,105,None,{'Values':[r]})
    def chart(side,title,cat,refs,typ='clusteredBarChart',asc=False):
        visual(typ,20+624*side,135,614,278,title,{'Category':[cat],'Y':refs},(cat,'Ascending') if asc else (refs[0],'Descending'))
    def table(title,refs):visual('tableEx',20,427,1238,274,title,{'Values':refs})
    pid='';seq=0
    page('01   Electrical recalls  |  2023–25')
    cards('Notices.All releases','Notices.In scope','Notices.Heat or fire','Notices.Battery ingestion')
    chart(0,'Heat or fire mentions by product family','Notices.Family',['Notices.Heat or fire'])
    chart(1,'Notice volume by announcement year','Notices.Year',['Notices.In scope','Notices.Heat or fire','Notices.Battery ingestion'],'clusteredColumnChart',True)
    table('Signal review   /   Flags may overlap',['Notices.Year','Notices.Family','Notices.In scope','Notices.Heat or fire','Notices.Shock mentions','Notices.Battery ingestion','Notices.Update cues'])
    page('02   Specialist review  |  2025')
    cards('Pilot.Eligible in 2025','Pilot.FIFO hits','Pilot.Rules hits','Pilot.Assisted hits')
    chart(0,'Relevant notices reached with six weekly slots','Notices.Family',['Pilot.FIFO hits','Pilot.Assisted hits'])
    chart(1,'Relevant overflow by family','Notices.Family',['Pilot.Deferred'])
    table('Weekly batches   /   Select a family to trace individual decisions',['Pilot.Week','Pilot.ID','Notices.Product','Pilot.Routing','Pilot.FIFOposition','Pilot.AssistedPosition','Pilot.Target'])
    page('03   Weekly capacity  |  2025')
    cards('Pilot.Reviews used','Pilot.Eligible in 2025','Pilot.Assisted hits','Pilot.Deferred')
    chart(0,'Relevant notices reached by weekly slot limit','Curve.Slots',['Curve.By date','Curve.By glossary','Curve.By glossary and score'],'lineChart',True)
    chart(1,'Overflow by weekly slot limit','Curve.Slots',['Curve.Deferred cases','Curve.Heat deferred'],'lineChart',True)
    table('Six-slot cards   /   Marginal share compares each row with one fewer weekly slot',['Curve.Slots','Curve.Review count','Curve.By date','Curve.By glossary','Curve.By glossary and score','Curve.Deferred cases','Curve.Heat deferred','Curve.Scenario coverage','Curve.Marginal hit share'])
    page('04   Corrective action  |  Coverage')
    cards('Progress.Matched records','Progress.With a rate','Progress.With counts','Progress.Rate coverage')
    chart(0,'Offered actions   /   One notice can have several','Actions.Remedy',['Actions.Notices by action'])
    chart(1,'Notices with a reported total rate by family','Notices.Family',['Progress.With a rate'])
    table('23 Nov 2026   /   Rates have different denominators. Blanks indicate unavailable data.',['Progress.ID','Notices.Product','Progress.Affected','Progress.Corrected','Progress.Consumer share','Progress.Total share'])
    save(root/'pages'/'pages.json',{**definition('pagesMetadata','1.0.0'),'pageOrder':pages,'activePageName':pages[0]})
    print('Power BI project written.',len(pages),'pages')
if __name__=='__main__':project()
