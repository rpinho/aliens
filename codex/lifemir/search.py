from pathlib import Path
import json,hashlib,csv,urllib.parse,urllib.request,concurrent.futures
services=dict(esa='https://sky.esa.int/esasky-tap/tap/sync',mast='https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync',eso='https://archive.eso.org/tap_obs/sync',irsa='https://irsa.ipac.caltech.edu/TAP/sync',gaia='https://gea.esac.esa.int/tap-server/tap/sync')
q={}
points=[(78.4438324,-25.186575),(15*(5+13/60+46.539/3600),-25-11/60-10.82/3600),(15*(5+13/60+46.632/3600),-25-11/60-11.37/3600)]
box="s_ra BETWEEN 78.243 AND 78.644 AND s_dec BETWEEN -25.387 AND -24.986"
for k,(ra,dec) in enumerate(points):
 p=f"POINT('ICRS',{ra},{dec})"
 for typ in ('images','spectra'):
  q[f'miri_{typ}_{k}']='esa',f"SELECT count(*) AS n FROM observations.mv_v_v_esasky_jwst_{typ}_miri_fdw_fdw WHERE 1=CONTAINS({p},fov)"
 q[f'mast_{k}']='mast',f"SELECT TOP 500 obs_collection,instrument_name,obs_id FROM ivoa.obscore WHERE obs_collection='JWST' AND 1=CONTAINS({p},s_region)"
 q[f'eso_{k}']='eso',f"SELECT DISTINCT obs_collection,instrument_name,dataproduct_type FROM ivoa.obscore WHERE 1=CONTAINS({p},s_region)"
 q[f'irsa_{k}']='irsa',f"SELECT DISTINCT obs_collection,instrument_name FROM ivoa.obscore WHERE 1=CONTAINS({p},s_region)"
q['mast_box']='mast',f"SELECT TOP 500 obs_collection,instrument_name,obs_id FROM ivoa.obscore WHERE obs_collection='JWST' AND {box}"
q['eso_box']='eso',f"SELECT DISTINCT obs_collection,instrument_name FROM ivoa.obscore WHERE em_max>8e-6 AND {box}"
q['akari']='irsa',"SELECT TOP 5 * FROM akari_irc WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',78.44380169,-25.186525,0.01667))"
q['allwise']='irsa',"SELECT designation,ra,dec,w1mpro,w2mpro,w3mpro,w4mpro,w1snr,w3snr,w4snr,cc_flags,ext_flg,nb FROM allwise_p3as_psd WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',78.44380169,-25.186525,0.59)) AND (w3snr>=5 OR w1snr>=100)"
q['gaia']='gaia',"SELECT source_id,ra,dec,pmra,pmdec,phot_g_mean_mag,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',78.44380169,-25.186525,0.6)) AND phot_g_mean_mag<19 AND pmra IS NOT NULL"
q['frames']='irsa',"SELECT scan_id,frame_num,band,scangrp,mjd_obs,qual_frame,saa_sep,moon_sep,qual_scan FROM allsky_4band_p1bm_frm WHERE 1=CONTAINS(POINT('ICRS',78.44380169,-25.186525),s_region) AND band in (1,3)"
def get(key):
 name,query=q[key]
 url=services[name]+'?'+urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=query))
 p=Path(f'archive/{key}.csv')
 try:
  if not p.exists():
   with urllib.request.urlopen(url,timeout=50)as r:d=r.read()
   assert b'ERROR' not in d[:200]
   p.write_bytes(d)
  print(key,len(p.read_bytes()),p.read_text()[:55],flush=True)
  return dict(key=key,url=url,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
 except Exception as e:
  print(key,e,getattr(e,'read',lambda:b'')()[:280],flush=True)
  return dict(key=key,url=url,error=str(e))
if __name__=='__main__':
 Path('archive').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(5)as pool:out=list(pool.map(get,q))
 Path('queries.json').write_text(json.dumps(out,indent=1))
