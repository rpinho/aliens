# Build field-only quick-look independently while long download runs.
from pathlib import Path
from standard import *
from assess import *
import os,time
where=Path('..').resolve()/'preview';raw=Path('..').resolve()/'raw'
where.mkdir(exist_ok=True)
for f in ['validation_gaia.csv','target_reference.csv','W1.txt','matches.csv']:
 p=where/f
 if not p.exists():p.symlink_to(Path(f).resolve())
jobs=json.loads(Path('planned.json').read_text())
for b in [4,5,1,2]:
 done=[q for q in jobs if q['d']==b];temp=where/str(b)
 temp.mkdir(exist_ok=True)
 for f in ['validation_gaia.csv','target_reference.csv','W1.txt','matches.csv']:
  p=temp/f
  if not p.exists():p.symlink_to(where/f)
 os.chdir(temp)
 while not all((raw/q['file']).exists() for q in done):time.sleep(3)
 for r in done:r['sha256']=hashlib.sha256((raw/r['file']).read_bytes()).hexdigest()
 Path('files.json').write_text(json.dumps(jobs))
 cut(raw,False,False,[b]);measure(False,False)
 F=source('field');r=qualify(F)
 print(b,[(g,sum(q['passed']for q in r if q['b']==b and q['group']==g))for g in ['bright','all','color','east','west']],flush=True)
