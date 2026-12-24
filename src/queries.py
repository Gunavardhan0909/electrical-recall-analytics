"""Read the fixed query workbook in a terminal without a separate SQLite client."""
import sqlite3
from pathlib import Path
import pandas as pd
db=sqlite3.connect('file:data/quality.sqlite?mode=ro',uri=True)
for statement in Path('sql/04_investigate.sql').read_text().split(';'):
    if statement.strip():
        print('\n',statement.strip(),'\n',pd.read_sql_query(statement,db).to_string(index=False))
db.close()
