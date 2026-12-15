from gather import *
from astropy.table import Table
from astropy.io import fits
def url(q,typ):
 t=str(q['filefracday']);ymd=t[:4]+'/'+t[4:8]+'/'+t[8:]
 name=f"ztf_{t}_{q['field']:06d}_{q['filtercode']}_c{q['ccdid']:02d}_o_q{q['qid']}_{typ}.fits"
 return 'https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/'+ymd+'/'+name
def fetch(q,path,kw):
 p=folder/path
 if not p.exists():
  r=requests.get(q,params=kw,timeout=45);print(path,r.status_code,len(r.content),flush=True)
  if r.ok:p.write_bytes(r.content)
if __name__=='__main__':
 fetch('https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves','ztf.csv',dict(POS='CIRCLE 301.56432 44.45684 0.00055556',FORMAT='CSV'))
 for q in Table.read(folder/'irsa1.html',format='ascii.ipac'):
  fetch(url(q,'sciimg'),str(q['filtercode'])+'.fits',dict(center='301.56432,44.45684',size='0.02'))
