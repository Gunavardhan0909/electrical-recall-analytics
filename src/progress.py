"""Read only the public current worksheet, including its cached formula results."""
import xml.etree.ElementTree as et
from zipfile import ZipFile
from pathlib import Path
def snapshot(f):
    with ZipFile(f) as z:
        sheets=et.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')
        assert sheets[0].get('state','visible')=='visible' and all(x.get('state') in ['hidden','veryHidden'] for x in sheets[1:])
        ss=[''.join(t.itertext()) for t in et.fromstring(z.read('xl/sharedStrings.xml'))]
        rows=et.fromstring(z.read('xl/worksheets/sheet1.xml')).findall('.//{*}row')
        for row in rows:
            d={c.get("r")[0]:ss[int(v)] if c.get("t")=="s" else v for c in row.findall('{*}c') if (v:=c.findtext('{*}v')) is not None}
            if d:yield d
if __name__=='__main__':
    for i,d in enumerate(snapshot('raw/MPR_November_2026.xlsx')):
        print(d if i<4 else [d.get(k,'') for k in 'ADEFGHIJKL'])
