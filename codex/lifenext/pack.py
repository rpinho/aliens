from pathlib import Path
import csv,json,io,sys,hashlib
import numpy as np
from astropy.io import fits
from astropy.coordinates import SkyCoord,EarthLocation
from astropy.time import Time
from astropy.utils import iers
from astropy import units as u
from scipy.spatial import cKDTree
iers.conf.auto_download=False
def stars():
 g=list(csv.DictReader(open('field.csv')))
 g.sort(key=lambda r:r['source_id']!='2081900940499099136')
 scale=np.array([np.cos(np.deg2rad(44.45684)),1.])*3600
 p=np.array([[float(r[k])for k in ['ra','dec']]for r in g])
 pm=np.array([[float(r[k])for k in ['pmra','pmdec']]for r in g])
 p=p+3.67*pm/1000/scale
 sep=cKDTree(p*scale).query(p*scale,k=2)[0][:,1]
 ids=np.where((sep>9)&(np.array([float(r['ruwe'] or 10)for r in g])<1.4))[0]
 assert ids[0]==0
 return p[ids],ids,[g[i]for i in ids],scale
def read(base,i,ranged):
 p=base/(str(i)+('.range' if ranged else '.fits.fz'))
 if ranged:
  b=p.read_bytes();h=fits.Header.fromstring(b[2880:43200],sep='')
  cat=fits.BinTableHDU.fromstring(b[43200:]);a=cat.data
  return h,a,-1,-1
 with fits.open(p)as f:
  h=f['SCI'].header;a=f['CAT'].data.copy()
  if h["WCSERR"]!=0:return h,a,-1,-1
  d=np.hypot((a['ra']-301.56432)*.714,a['dec']-44.45684)
  k=d.argmin();x,y=[int(round(a[c][k]))-1 for c in ['x','y']]
  # Pixel-level quality at target in both core and surrounding aperture
  core=f['BPM'].section[y-4:y+5,x-4:x+5]
  sky=f['SCI'].section[y-4:y+5,x-4:x+5]
  return h,a,int((core!=0).sum()),float(np.nanmax(sky))
def main(base):
 rows={r['id']:r for fname in ('historical','dates')for r in json.load(open(fname+'.json'))}
 coord,ids,g,scale=stars()
 fields=['fluxaper6','flux','fluxaper5','fluxerr6','fluxerr','fluxerr5','flag','peak','fwhm']
 meta=[];data=[]
 for ranged in [False,True]:
  for r in json.load(open('ranges.json' if ranged else 'hist_dl.json')):
   if 'error'in r:continue
   i=r['id'];p=base/(str(i)+('.range' if ranged else '.fits.fz'))
   assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha']
   h,a,bad,peak=read(base,i,ranged)
   row=rows[i];assert row['INSTRUME']==h['INSTRUME'] and row['FILTER']==h['FILTER'] and h['DATE-OBS'][:19]==row['DATE_OBS'][:19]
   if h["WCSERR"]!=0:
    print("skip bad WCS",i,h["WCSERR"]);continue
   assert "ra" in a.names and "dec" in a.names
   xy=np.stack([a['ra'],a['dec']],1)
   d,ind=cKDTree(xy*scale).query(coord*scale)
   good=d<=1.5
   v=np.array([a[k][ind]for k in fields]).T.astype(float)
   v[~good]=np.nan
   data.append(v)
   meta.append([i,h['INSTRUME'],h['FILTER'],h['DATE-OBS'],h['EXPTIME'],h['AIRMASS'],h['L1FWHM'],h['SATURATE'],h['WCSERR'],h['LONGITUD'],h['LATITUDE'],h['HEIGHT'],bad,peak,d[0]])
 dt=[];target=SkyCoord(*coord[0],unit='deg')
 for site in sorted(set(r[1]for r in meta)):
  ix=np.where(np.array([r[1]for r in meta])==site)[0]
  a=[meta[i]for i in ix]
  location=EarthLocation.from_geodetic(*a[0][9:12])
  assert all(np.allclose(r[9:12],a[0][9:12])for r in a)
  t=Time([r[3]for r in a],scale='utc',location=location)+np.array([r[4]for r in a])*u.s/2
  b=(t.tdb+t.light_travel_time(target)).jd
  for i,j in zip(ix,b):meta[i].append(j)
 with open('meta.csv','w')as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow('id camera band date exposure airmass seeing saturation wcs lon lat alt bad peak separation BJD'.split());w.writerows(meta)
 np.savez_compressed('LCO.npz',data=np.array(data),fields=fields,ids=ids)
 p=base/'tess15.fits'
 assert hashlib.sha256(p.read_bytes()).hexdigest()==json.load(open('tess15.json'))['sha']
 with fits.open(p)as f:
  assert f[0].header['TICID']==185336364 and f[0].header['SECTOR']==15 and f[1].header['BJDREFI']==2457000
  q=f[1].data
  k=abs(q['TIME']-1730.164)<2.5
  np.savez_compressed('tess15.npz',t=q['TIME'][k]+2457000,pdc=q['PDCSAP_FLUX'][k],sap=q['SAP_FLUX'][k],quality=q['QUALITY'][k])
if __name__=='__main__':main(Path(sys.argv[1]))
