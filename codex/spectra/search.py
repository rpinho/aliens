"""Report actual coordinate matches, not total catalog row counts."""
from measure import save
import numpy as np,csv
objects={'PSF':(225.88119481385638,.13643171947731364),'EXP':(225.8812459242979,.13677892829621371)}
def dist(ra,dec,q):
 a,d=objects[q]
 ar=np.deg2rad(np.asarray(ra,dtype=float)-a)/2
 de=np.deg2rad(np.asarray(dec,dtype=float)-d)/2
 f=np.sin(de)**2+np.cos(np.deg2rad(d))*np.cos(2*de+np.deg2rad(d))*np.sin(ar)**2
 return np.rad2deg(2*np.arcsin(np.sqrt(f)))*3600
def query(n):
 return list(csv.DictReader([s for s in open('queries/'+n+'.csv') if not s.startswith('#')]))
def run():
 rows=[];matches=[]
 def check(cat,ra,dec):
  row=dict(catalog=cat,rows=len(ra));near=np.zeros(len(ra),bool)
  for obj in objects:
   d=dist(ra,dec,obj);near|=(d<3)
   row['min_'+obj]=round(float(np.nanmin(d)),5) if len(d) else ''
  row['either_3arcsec']=int(sum(near));rows.append(row)
  return near
 f=np.load('position_check.npz')
 for program in ['dark','bright','backup']:
  for typ,coord in [('t','TARGET'),('e','FIBER')]:
   prefix=program+'_'+typ+'_'
   get=lambda k:f[prefix+k]
   m=check('DR1_'+program+'_'+coord,get(coord+'_RA'),get(coord+'_DEC'))
   if typ=='e':
    for j in np.where(m)[0]:matches.append(dict(program=program,**{k:get(k)[j] for k in ['TARGETID','FIBER_RA','FIBER_DEC','NIGHT','EXPID','FIBER','FIBERSTATUS']}))
 assert sorted(q['EXPID'] for q in matches)==[124035,124142]
 for c in ['dr17','dr18','dr19','dr18_wide','dr19_wide','lrs','mrs']:
  x=query(c)
  for suff in (['','_obs'] if c in ['lrs','mrs'] else ['']):
   assert not any(check(c+suff,[q['ra'+suff] for q in x],[q['dec'+suff] for q in x]))
 for c in ['dr19_sp','dr19_all','dr19_all_box','dr19_sp_box']:
  x=query(c)
  pref='fiber_' if c=='dr19_sp_box' else ''
  assert len(x)>0 and not any(check(c,[q[pref+'ra'] for q in x],[q[pref+'dec'] for q in x]))
 ids=lambda name:{q['specObjID'] for q in query(name)}
 assert ids('dr18_wide')==ids('dr19_wide') and len(ids('dr19_wide'))==17
 gaia=query('gaia')
 near=check('Gaia sources',[q['ra'] for q in gaia],[q['dec'] for q in gaia])
 assert sum(near)==1
 assert not any(q[k]=='true' for q,ok in zip(gaia,near) if ok for k in ('has_xp_continuous','has_xp_sampled','has_rvs'))
 assert not query('eso_spectra') and {q['dataproduct_type'] for q in query('esocov')}=={'image'}
 save('registry',rows);save('known',matches)
if __name__=='__main__':run()
