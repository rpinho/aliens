from transfer import *
import math
from datetime import datetime
def fixed(v):
 t=abs(v)
 return np.sign(v)*(3600*(t//10000)+60*((t%10000)//100)+t%100)
def check():
 c=rows('controls');assert len(c)==60
 b=rows('beams').reshape(3,4)
 assert np.max(abs(b['alt20']/b['adu20']-1))<.0002
 assert np.max(abs(b['mean20']/b['adu20']-1))<.02
 assert np.max(b['moment_delta'])<.3
 assert np.all(np.abs(b['onlyA'][:,:2]/b['adu20'][:,:2]-1)<.03)
 assert np.all(np.abs(b['onlyB'][:,2:]/b['adu20'][:,2:]-1)<.03)
 for m in ['matched','aperture']:
  t=c[c['method']==m]
  s=t[t['kind']=='blank']['sd']
  v=t[(t['kind']=='injection')&(t['dx']==0)]['median_response']
  assert np.max(abs(v-1))<(.14 if m=='matched' else .04)
  assert np.max(s)<(.5 if m=='matched' else 1.8)
  print(m,'blank rms',s,'bracketing response',v.min(),v.max())
 assert c[(c['kind']=='injection')&(abs(c['flux'])==20)]['sign_correct'].min()==1
 # Confirm apparent coordinates in header are approximately half-throw offsets, not requested sky target
 for k in ['standard','manifest']:
  for row in manifest(k)[:6 if k=='standard' else 2]:
   hd=load(row);h=hd[0].header
   t=lambda key:h['ESO TEL TARG '+key]
   dt=(datetime.fromisoformat(h['DATE-OBS'])-datetime(2000,1,1,12)).total_seconds()/31557600
   dx=(15*fixed(t('ALPHA'))-3600*h['RA'])*math.cos(math.radians(h['DEC']))+dt*t('PMA')
   dy=fixed(t('DELTA'))-3600*h['DEC']+dt*t('PMD')
   print(h['ESO OBS TARG NAME'],h['ESO SEQ NODPOS'],'command minus header arcsec',round(dx,3),round(dy,3))
   d=h['ESO TEL CHOP THROW']/2
   assert abs(dx-(d if h['ESO SEQ NODPOS']=='A'else -d))<.35 and abs(dy-d)<.1
 # Independently check square response with an imperfect PSF and one masked dead pixel.
 q=np.load('templates.npy')
 for t in q:
  raw=ap(t,40,40)
  bad=t.copy();bad[40,40]=0
  print('one central dropped pixel loss fraction',round(1-ap(bad,40,40)/raw,5))
  assert 0<1-ap(bad,40,40)/raw<.01
 print('controls pass')
if __name__=='__main__':check()
