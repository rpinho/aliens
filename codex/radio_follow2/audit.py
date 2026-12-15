import numpy as np,json
from pathlib import Path
from test import panel,clip,register,run
import track
h=json.load(open('headers.json'))
P=3427507728.
def meta():
 d=json.load(open('P20-09.json'))
 seq=[r['scans'] for r in d['cadences']]
 ii=[i for i,r in enumerate(h)if abs(r['center_freq']-P/1e6)<=350]
 cads=[];j=0
 while j+5<len(ii):
  t=ii[j:j+6]
  if [h[i]['target'][-1]for i in t]==list('SRSRSR') and np.all(np.diff([h[i]['mjd']for i in t])*86400<600):
   cads.append(t);j+=6
  else:j+=1
 names=[[Path(h[i]['url']).name for i in a]for a in cads]
 assert names[:3]==seq
 starts=[a[0]for a in cads]
 obs=[float(t.split('&')[1])for t in Path('cadences.txt').read_text().splitlines()]
 assert [round(h[i]['header']['tstart'],6)for i in (2,19,31,42,48)]==obs
 assert 48 not in starts[:3] and 31 not in starts[:3]
 print('Eligible starts',starts)
 return {'starts':starts,'matched_record_number':starts.index(48)+1,'june_record_number':starts.index(31)+1}
def checks():
 m=meta()
 # All comparison stars in file order, no selection of successful controls.
 stars=json.load(open('coord_data.json'))
 rows=Path('coords.txt').read_text().splitlines()+[Path('cadences.txt').read_text().splitlines()[-1]]
 out=[]
 for r,line in zip(stars+[h[48]],rows,strict=True):
  name,t,ra,d,*_=line.split(' & ')
  a,b,c=map(int,d.split(':'));assert a<0
  head=r['header'];dec=head['src_dej']
  assert r['target']==name+'_S' and abs(head['tstart']-float(t))*86400<2
  out.append([name,dec,round(3600*(dec-(a-b/60-c/3600)),2),round(3600*(dec-(a+b/60+c/3600)),2)])
 for i in (31,48):
  a=[r['header']for r in h[i:i+6]]
  assert all(r['src_raj']==a[0]['src_raj']and abs(r['src_dej']-a[0]['src_dej']+(k%2)*.5)<1e-8 for k,r in enumerate(a))
 m['name_headerDec_minusProperArcsec_minusMixedArcsec']=out
 # UTC times and barycentric projected shifts
 s=Path('horizons.txt').read_text().split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
 v=-np.array([line.split(',')[5:8]for line in s],float)
 t=np.array([float(line.split(',')[0])for line in s])-2400000.5
 assert np.max(abs(t[::3]-[h[i]['header']['tstart']for i in [*range(31,37),*range(48,54)]]))*86400<.001
 for k,a,d in [('table',15*(22+57/60+39/3600),-(29+37/60+22/3600)),('header',15*h[48]['header']['src_raj'],h[48]['header']['src_dej'])]:
  ra,dec=np.deg2rad([a,d])
  z=v@np.array([np.cos(ra)*np.cos(dec),np.sin(ra)*np.cos(dec),np.sin(dec)])*P/299792.458
  m[k+'_doppler_Hz_midpoint_delta_July_minus_June']=round(float(z[19]-z[1]),2)
  m[k+'_doppler_HzS_start_end_each_first_scan']=[round(float(z[k+2]-z[k])/292.057776128,6)for k in (0,18)]
 print(m);return m
def panel_mask(i):
 return abs(np.arange(108)-54+90/2.7939677238464355*(16*i+np.arange(16)[:,None])/95)>15
def corr(a,b,m):
 return float(np.corrcoef(a[m],b[m])[0,1])
def second_controls():
 rng=np.random.default_rng(1128)
 z=np.load('panels.npz')
 n=2048;ans=[]
 for j in range(n):
  i=1+j%5
  y=panel(z[str(i)],108)
  mask=panel_mask(i)
  planted=(y+rng.normal(0,.012,y.shape)).clip(0,1)
  shifted=np.roll(planted,int(rng.integers(1,108)),axis=1)
  scr=planted[rng.permutation(16)]
  ans.append([corr(y,b,mask)for b in [planted,shifted,scr]])
 a=np.array(ans)
 print('planted min, shifted max, scrambled max',a[:,0].min(),*a[:,1:].max(0))
 assert a[:,0].min()>.8 and np.max(a[:,1:])<.8
 return [round(float(v),6)for v in [a[:,0].min(),*a[:,1:].max(0)]]
def sample(x):
 candidates={i:x[f'p{i}_4']for i in (2,19,31,42,48)}
 y=panel(np.load('panels.npz')['0'],108)[[0,5,10,15]]
 mask=panel_mask(0)[[0,5,10,15]]
 estimates=register(candidates)
 d={}
 for i,a in candidates.items():
  best=max(t for t in estimates if t[1]==i);score=best[0]
  masked=corr(clip(a[:,4042:4150]),y,mask)
  d[i]=[round(score,6),*best[2:],round(masked,6)]
 print('date, best score, width, orientation, offset, masked score',d)
 assert estimates[0][1:]==(48,108,1,0) and d[31][0]>.50
 return d
if __name__=='__main__':checks();second_controls()
