"""Reproduce all analytical tables, database, PBIP and QA. Save issued Excel and PDF separately."""
from pathlib import Path
import subprocess,sys,os
os.chdir(Path(__file__).resolve().parent)
for args in [['src/build.py'],['src/pilot.py'],['src/lift.py'],['src/bi.py'],['-m','unittest','discover','-s','tests','-v']]:
    subprocess.run([sys.executable,*args],check=True)
