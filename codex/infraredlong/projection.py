"""Recompute epoch sensitivity, illustrative observing coordinates, and source counts."""
import csv,math,numpy as np
from pathlib import Path
def read(f):
 return list(csv.DictReader(open(f+'.csv')))
for name in ['miri_im','miri_sp','irac','miri_im_foot','miri_sp_foot','irac_foot','seip_fov','seip_near','seip_sources','jwst']:
 assert int(read(name)[0]['n'])==0
assert int(read('orion')[0]['n'])>0 and int(read('seip_orion')[0]['n'])>0
assert len(read("gnear"))==1 and not read("akari")
t=read('gnear')[0]
assert t['source_id']=='5628404318169472'
ra,dec,pmra,pmdec=(float(t[k]) for k in ('ra','dec','pmra','pmdec'))
pm=np.array([pmra,pmdec])/1000
den=np.array([math.cos(math.radians(dec)),1])*3600
wt=[float(r['t_min']) for r in read('wise_ob') if float(r['em_min'])>1e-5 and float(r['t_max'])-float(r['t_min'])<.002]
ep=2000+(np.mean(wt)-51544.5)/365.25
alt=[2000+(e-51544.5)/365.25 for e in (min(wt),max(wt))]
r=read('result')[0]
assert r['anchor']=='ga' and r['band']=='3'
off=np.array([float(r['east']),float(r['north'])])
frac=1-1/7.578659525144652
pos=np.array([ra,dec])
star=pos+pm*(ep-2016)/den
fixed=star+off/frac/den
future=pos+pm*11/den
def fmt(v): return ', '.join('%.7f'%z for z in v)
print('J%.3f star'%ep,fmt(star),'fixed background if all of W3 excess',fmt(fixed))
print('J2027.0 star',fmt(future),'nominal shift',fmt((future-star)*den),'arcsec')
print('Shift length %.4f arcsec, hypothetical background %.4f arcsec from future star'%(np.linalg.norm((future-star)*den),np.linalg.norm((future-fixed)*den)))
print('Extrema epochs', fmt(alt),'maximum shift of target from proxy',np.max(np.abs(np.array(alt)-ep))*np.linalg.norm(pm))
g={r["source_id"]:r for r in read('gfield')}
for time in [ep,*alt]:
 offsets=[]
 for row in read('fits'):
  if row['band']!='3' or row['width_free']!='0' or not row['gaia']:continue
  ga=g[row['gaia']]
  v=np.array([float(ga[k]) for k in ('pmra','pmdec')])/1000
  shift=np.array([float(row['east'])-float(row['gae']),float(row['north'])-float(row['gan'])])-v*(time-ep)
  if row['gaia']==t['source_id']: main=shift
  else: offsets.append(shift)
 print('Epoch %.4f, fixed matches W3 distance %.5f arcsec'%(time,np.linalg.norm(main-np.median(offsets,axis=0))))
