from catalog import *
import numpy as np
main='2081900940499099136'
near='2081900944807842560'
def rows(n):return list(csv.DictReader(open(n+'.csv')))
def stars(n):return {r['source_id']:r for r in rows(n)}
def select():
 c=stars('match');r=c[main]
 m=[p for k,p in c.items() if k!=main and p['astrometric_params']==r['astrometric_params'] and p['astrometry_origin']==r['astrometry_origin'] and p['ruwe'] and int(p['astrometric_n_good_obs_al'])>0]
 def residual(p):
  return sum(((float(p[key])-float(r[key]))/s)**2 for key,s in [('phot_g_mean_mag',.2),('bp_rp',.15),('astrometric_n_good_obs_al',100),('ra',1.4),('dec',1.)])
 return sorted(m,key=residual)
if __name__=='__main__':
 from astropy.coordinates import SkyCoord
 import astropy.units as u
 for i in '34':
  c=stars('dr'+i)
  x,y=[SkyCoord(float(c[id]['ra'])*u.deg,float(c[id]['dec'])*u.deg) for id in [main,near]]
  print(i,x.separation(y).arcsec,x.separation(SkyCoord(301.564386*u.deg,44.456886*u.deg)).arcsec)
  assert x.separation(y).arcsec>1.8 and x.separation(SkyCoord(301.564386*u.deg,44.456886*u.deg)).arcsec<.4
 assert stars('nss_multiplicity')[main]['related_sources']=='('+near+')'
 assert stars('nss_multiplicity')[near]['related_sources']=='('+main+')'
 for f in ['nss_two_body_orbit','nss_multiple_orbits','nss_acceleration_astro','nss_vim_fl']:assert not rows(f)
 assert stars('all_source_astrometry')[main]['astrometric_n_good_obs_al']=='798'
 m=select()
 for n in [32,128,len(m)]:
  p=m[:n];print(len(p),sum(float(row['ruwe'])<=float(c[main]['ruwe'])for row in p),'at or below target RUWE')
 print([v['source_id']for v in m[:8]])
 p=stars('pair')[main]
 assert p['source_id_secondary']==near and p['solution_type']=='ResolvedPairFixed'
 sep=float(p['separation'])
 assert abs(sep/float(p['parallax'])-float(p['separation_au']))<.01
 assert abs(x.separation(y).arcsec*1000-sep)<1
 print(p['solution_type'],sep,'mas',float(p['separation_au']),'projected au')
