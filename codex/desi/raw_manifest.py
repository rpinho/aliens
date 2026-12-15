"""Manifest for the public FITS downloads and the exact byte ranges fetched for coadds."""
from get import *
rows=list(csv.DictReader(open('targets.csv')))
req={url for r in rows for url in urls(r,['redrock','sky','cframe'])}
req.update(next(urls(dict(r,cam=b),['cframe'])) for r in rows if r['cam']=='z' for b in ('br' if r['hp']=='9048' else 'r'))
req.update('https://raw.githubusercontent.com/desihub/redrock-templates/0.8/rrtemplate-star-'+k+'.fits' for k in ['G','A'])
with open('raw_manifest.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['url','bytes','sha256','byte_offset'])
 for url in sorted(req):
  p=raw/url.split('/')[-1];w.writerow([url,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),0])
 for p in sorted(raw.glob('*.part')):
  hp,offset,n=p.stem.split('_')
  url=next(urls(next(r for r in rows if r['hp']==hp),['coadd']))
  assert p.stat().st_size==int(n)
  w.writerow([url,n,hashlib.sha256(p.read_bytes()).hexdigest(),offset])
