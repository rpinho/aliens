from pathlib import Path
import tarfile,json,hashlib,sys,pymupdf as m
src=Path(sys.argv[1]);journal=Path(sys.argv[2])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='4aaa77681a1f6aaa8c201343c4531f33a9dba208be532c10406d3481056f755d'
assert hashlib.sha256(journal.read_bytes()).hexdigest()=='52ef24bfbff6e8e67bc2b4c8063b86e2c6a3f13b68cf0cf1631f0098a3218a6d'
with tarfile.open(src)as t:
 names=t.getnames();s=t.extractfile('main.tex').read().decode().splitlines()
 examples={n:r for n,r in enumerate(s,1)if '3_TIC'in r and 'includegraphics'in r}
 row=s[340].split('&')
j=m.open(journal)
assert 'Figure 5. Dynamic spectra (waterfall plots) of four representative events'in j[4].get_text()
assert 'TIC459942762\n430.01\n4.018554669\n4.540889327\n66.5727\n0.58644\n12/21/2019 6:56\nX' in j[7].get_text()
Path('inventory.json').write_text(json.dumps(dict(members=names,examples=examples,target=[r.strip().rstrip('\\').strip()for r in row],journal_panels=4),indent=1))
