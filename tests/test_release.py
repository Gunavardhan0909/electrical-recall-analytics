import pandas as pd
import base64,gzip,json,re,sys,sqlite3,unittest
from pathlib import Path
from xml.etree import ElementTree as et
from zipfile import ZipFile
sys.path.insert(0,'src')
from intake import route
from build import clean
class Release(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect('file:data/quality.sqlite?mode=ro',uri=True)
    def tearDown(self):self.db.close()
    def query(self,sql):return self.db.execute(sql).fetchall()
    def test_window(self):
        self.assertEqual(self.query('select year,all_notices,scoped,heat_fire,battery_ingestion from annual'),[(2023,323,78,45,0),(2024,305,98,50,3),(2025,422,138,59,25)])
        self.assertEqual(self.query("select year from notice where notice_id='26-011'"),[(2025,)])
    def test_clean(self):
        self.assertEqual(clean('A&nbsp;  <b>plug</b>\n B'),'A plug B')
    def test_quarantine(self):
        r=pd.read_csv('snapshot/window.csv.gz',nrows=2,keep_default_na=False,dtype=str)
        bad=r.copy();bad.loc[0,'Date']='???';bad.loc[1,'Recall Number']='wrong'
        for f in (pd.concat([r,r],ignore_index=True),bad):
            accepted,rejected=route(f,None);self.assertTrue(accepted.empty);self.assertEqual(len(f),len(rejected))
    def test_keys(self):
        d=sqlite3.connect(':memory:');d.executescript(Path('sql/01_schema.sql').read_text())
        with self.assertRaises(sqlite3.IntegrityError):d.execute("INSERT INTO remedy VALUES ('99-999','Repair')")
        d.execute("INSERT INTO family VALUES ('test')")
        with self.assertRaises(sqlite3.IntegrityError):d.execute("INSERT INTO family VALUES ('test')")
        d.close()
    def test_progress(self):
        self.assertEqual(self.query("select count(*),count(total_pct),count(corrected) from mpr_match where match_state='Matched'"),[(12,11,6)])
        self.assertEqual(self.query("select total_pct from progress where notice_id='23-727'"),[(None,)])
        self.assertEqual(self.query("select total_pct from progress where notice_id='24-109'"),[(0,)])
    def test_revision(self):
        self.assertEqual(self.query("select count(*),count(distinct linked_group),sum(followup) from scoped"),[(314,310,8)])
    def test_queue(self):
        self.assertEqual(self.query("select used_slots,fifo_hits,rules_hits,model_hits,assisted_hits,heat_deferred from capacity_curve where k=6 and year=2025"),[(285,93,128,126,133,0)])
        for k,used,hits,held in self.query('select k,used_slots,assisted_hits,relevant_deferred from capacity_curve where year=2025'):
            self.assertEqual(hits+held,138)
            self.assertLessEqual(used,51*k)
            self.assertLessEqual(hits,used)
    def test_data_exports(self):
        a=pd.read_parquet('data/notices.parquet').sort_values('notice_id').reset_index(drop=True)
        b=pd.read_sql_query('select * from notice order by notice_id',self.db)
        pd.testing.assert_frame_equal(a[b.columns],b,check_dtype=False)
    def test_bi_static(self):
        m=json.loads(Path('PowerBI/Recall.SemanticModel/model.bim').read_text())['model']
        snap=json.loads(Path('data/bi_snapshot.json').read_text())
        fields={}
        for t in m['tables']:
            src=t['partitions'][0]['source']['expression'][1]
            enc=''.join(re.findall('"([^"]+)"',src))
            self.assertEqual(json.loads(gzip.decompress(base64.b64decode(enc))),snap[t['name']])
            fields[t['name']]={k:{v['name'] for v in t[k]} for k in ('columns','measures')}
        for r in m['relationships']:
            a,b=r['fromTable'],r['toTable']
            self.assertLessEqual({v[r['fromColumn']] for v in snap[a]},{v[r['toColumn']] for v in snap[b]})
        root=Path('PowerBI/Recall.Report/definition/pages')
        pages=json.loads((root/'pages.json').read_text())['pageOrder'];self.assertEqual(len(pages),4)
        for pid in pages:
            page=json.loads((root/pid/'page.json').read_text())
            files=list((root/pid/'visuals').glob('*/visual.json'));self.assertEqual(len(files),7)
            for path in files:
                obj=json.loads(path.read_text());p=obj['position']
                self.assertLessEqual(p['x']+p['width'],page['width']);self.assertLessEqual(p['y']+p['height'],page['height'])
                for role in obj['visual']['query']['queryState'].values():
                    for field in role['projections']:
                        k,v=next(iter(field['field'].items()))
                        self.assertIn(v['Property'],fields[v['Expression']['SourceRef']['Entity']][k.lower()+'s'])
    def test_issued_excel(self):
        with ZipFile('outputs/Recall_Review.xlsx') as z:
            def vals(i):
                x=et.fromstring(z.read('xl/worksheets/sheet%d.xml'%i))
                return {k.get('r'):k.findtext('{*}v') for k in x.findall('.//{*}c') if k.get('t') not in ('str','s','inlineStr')}
            s=vals(2)
            for row in self.query('select k,fifo_hits,rules_hits,assisted_hits,model_hits,used_slots,relevant_deferred,heat_deferred from capacity_curve where year=2025'):
                self.assertEqual(row,tuple(int(float(s[l+str(row[0]+6)])) for l in 'BCDEFGHI'))
            self.assertEqual(int(float(vals(1)['D13'])),133)
            self.assertTrue(all(len(a.findall('{*}pt'))==15 for a in et.fromstring(z.read('xl/drawings/charts/chart1.xml')).findall('.//{*}numCache')))
if __name__=='__main__':unittest.main()
