from input import *
from fetch import parse
from gather import P,dp,dates
from urllib.parse import parse_qs,urlsplit
from astropy.io import fits
from astropy.wcs import WCS
import re
def verify():
 sources=sorted(p for p in folder.iterdir()if p.name not in ('downlog','lcolog','baselog') and not re.match(r'^[0-9a-f]{20}\.html$',p.name))
 write('sources.csv',[dict(name=f.name,sha=hashlib.sha256(f.read_bytes()).hexdigest())for f in sources])
 out=[]
 for n in dates:
  out.extend(read(folder/f'cycle{n}.csv'));out.extend(read(folder/f'base{n}.csv'))
 out.extend(read(folder/'tail.csv'))
 assert len(out)==len({tuple(list(q.values())[1:])for q in out})
 for q in json.load(open(folder/'queries.json'))+json.load(open(folder/'baselist.json')):
  p=folder/q['path']
  assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha']
  assert p.name==hashlib.sha256(q['url'].encode()).hexdigest()[:20]+'.html'
  params=parse_qs(urlsplit(q['url']).query)
  def date(v):return Time(v,scale='utc').jd if '-'in v else float(v)
  a,b=[date(params[k][0])for k in ['start_date','end_date']]
  # The displayed JD 2457609.6875 is on the earlier side in the split query.
  # Resolve rounded times from page membership, never invent additional precision.
  displayed=lambda r:np.nextafter(float(r['jd']),-np.inf) if r['jd']=='2457609.6875' else float(r['jd'])
  selected=sorted(list(r.values())[1:]for r in out if a<=displayed(r)<b and r['observer']in params.get('observer',[r['observer']]))
  assert len(selected)==q['n'],(q['url'],len(selected),q['n'])
  if q['n']<=25:assert sorted(r[1:]for r in parse(p))==selected
 rows=[]
 for n in dates:
  l=Time(dates[n][0]).jd;r=l+(3 if n==2 else 2)
  t=T+n*P;size=.4415+dp*abs(n)
  assert bjd(l)<t-size and bjd(r)>t+size
  z=np.array([float(q['jd'])for q in out if l<=float(q['jd'])<r])
  av=abs(bjd(z)-t)
  raw=json.loads((folder/f'lco{n}.json').read_text())
  assert not raw['next']
  jd=np.array([Time(q['DATE_OBS']).jd+q['EXPTIME']/172800 for q in raw['results']])
  p=abs(bjd(jd)-t) if len(jd)else np.array([])
  bmin=None;bcount=0
  if n!=2:
   bj=np.array([float(q['Julian Date'])for q in read(folder/f'baa{n}.csv')])
   bmin=np.min(abs(bjd(bj)-t))*24;bcount=len(bj)
   assert bmin>24*size
  rows.append(dict(cycle=n,center=shift(t),begin=shift(t-size),end=shift(t+size),aavso_rows=len(z),aavso_hits=sum(av<size),lco=len(jd),lco_hits=sum(p<size),baa=bcount,baa_min_h=bmin))
 assert [q['aavso_hits']for q in rows]==[3,4,9]
 assert [q['lco_hits']for q in rows]==[12,0,0]
 assert not json.loads((folder/'lco3.json').read_text())['results']
 assert not read(folder/'ztf.csv')
 write('coverage.csv',rows)
 ans=[]
 for key in ['zr','zg']:
  h=fits.getheader(folder/(key+'.fits'));img=fits.getdata(folder/(key+'.fits'))
  y,x=np.indices(img.shape);w=WCS(h)
  xx,yy=w.world_to_pixel_values(301.56432,44.45684)
  core=img[np.hypot(x-xx,y-yy)<4]
  n=int(sum(core>h['SATURATE']))
  assert abs((h['OBSJD']-T-P)*24)<3 and n>=1
  ans.append(dict(filter=key,t=h['OBSJD'],peak=core.max(),sat=h['SATURATE'],satpixels=n))
 write('saturation.csv',ans)
if __name__=='__main__':verify()
