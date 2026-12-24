"""Derive the small reproducible analytical input from the two original CPSC exports."""
import csv, datetime, gzip, hashlib, json, re, sys
from pathlib import Path
from collect import verify
from progress import snapshot

FOLDER = Path("snapshot")
FIELDS = ["Recall Number","Date","Name of product","Recall Heading","Hazard Description",
          "Description","Units","Incidents","Remedy","Manufactured In","Remedy Type"]
def remove_contacts(s):
    s = re.sub(r"[\w.+-]+@[\w.-]+", "[contact omitted]", s)
    return re.sub(r"\b\d{3}[- .]\d{3}[- .]\d{4}\b","[phone omitted]",s)

def export():
    verify()
    FOLDER.mkdir(exist_ok=True)
    rows=[]
    with open("raw/recalls_recall_listing.csv",encoding="utf-8-sig",newline="") as source:
        for index,row in enumerate(csv.DictReader(source),1):
            if datetime.datetime.strptime(row["Date"],"%B %d, %Y").year in (2023,2024,2025):
                rows.append([index]+[remove_contacts(row[k]) for k in FIELDS])
    import io
    buf=io.StringIO()
    out=csv.writer(buf)
    out.writerow(["source_record"]+FIELDS)
    out.writerows(rows)
    (FOLDER/"window.csv.gz").write_bytes(gzip.compress(buf.getvalue().encode(),mtime=0))
    mpr=list(snapshot("raw/MPR_November_2026.xlsx"))
    (FOLDER/"progress.json").write_text(json.dumps(mpr,indent=2),encoding="utf8")
    files={k:hashlib.sha256((FOLDER/k).read_bytes()).hexdigest() for k in ("window.csv.gz","progress.json")}
    (FOLDER/"manifest.json").write_text(json.dumps(dict(source_count=index,rows=len(rows),checksums=files),indent=2))

def check_snapshot():
    meta=json.loads((FOLDER/"manifest.json").read_text())
    for name,expected in meta["checksums"].items():
        if hashlib.sha256((FOLDER/name).read_bytes()).hexdigest()!=expected:
            raise ValueError("Changed input file "+name)
    return meta["source_count"]

if __name__=="__main__":
    export()
