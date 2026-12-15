import json
from pathlib import Path
def inspect():
 rows=json.loads(Path('headers11.json').read_text())
 missing=[r for r in rows if 'failed'in r]
 valid=[r['header']for r in rows if 'header'in r]
 assert len(missing)+len(valid)==len(rows)==133
 assert all(r['failed']=='(404, None)'for r in missing)
 def limits(h):return sorted((h['fch1'],h['fch1']+(h['nchans']-1)*h['foff']))
 ranges=[limits(r)for r in valid]
 candidates=[float(a.split('&')[1])for a in Path('list11.txt').read_text().splitlines()]
 obstructed=sum(any(abs(t-r['mjd'])*86400<3 for r in missing)for t in candidates)
 return dict(n=len(rows),n404=len(missing),verified=len(valid),earliestMHz=min(a for a,b in ranges),includes2624=sum(a<=2624.951577<=b for a,b in ranges),dates=len(candidates),unavailable_starts=obstructed)
if __name__=='__main__':print(inspect())
