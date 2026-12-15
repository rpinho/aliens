from pathlib import Path
import hashlib,csv,sys
src=Path(sys.argv[1])
target='5628404318169472'
refs={r['source'] for r in csv.DictReader((src/'controls.csv').open())}-{target}
assert len(refs)==130
g=[r for r in csv.DictReader((src/'gaia.csv').open()) if r['source_id'] in refs|{target}]
assert len(g)==131
with open('gaia.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(g[0]),lineterminator='\n');w.writeheader();w.writerows(g)
for name in ('controls.csv','gaia.csv'):print(hashlib.sha256((src/name).read_bytes()).hexdigest(),name)
