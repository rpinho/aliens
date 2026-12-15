from search import *
import requests
tasks={
 'visits':"SELECT obs_collection,obs_id,instrument_name,em_min,em_max,t_min,t_max FROM ivoa.obscore WHERE 1=CONTAINS(POINT('ICRS',78.44380169,-25.186525),s_region) AND obs_collection IN ('wise_allsky','wise_3bandcryo')",
 'log':"SELECT TOP 1 * FROM allsky_4band_p1bm_frm",
 'trilog':"SELECT TOP 1 * FROM allsky_3band_p1bm_frm",
 'trimeta':"SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%3band%frm%'",
 'gaias':q['gaia'][1].replace('.6))','.48))'),
 'gemini':"https://archive.gemini.edu/jsonsummary/ra=78.4438/dec=-25.18652/sr=600",
 'mastcheck':"SELECT COUNT(*) AS n FROM ivoa.obscore WHERE obs_collection='JWST' AND "+box,
}
def save(k):
 query=tasks[k]
 name='gaia'if k.startswith('gaia')else ('mast' if k.startswith('mast')else 'irsa')
 url=query if query.startswith('https:')else services[name]+'?'+urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=query))
 try:
  r=requests.get(url,timeout=45)
  print(k,r.status_code,len(r.content),r.text[:320],flush=True);r.raise_for_status()
  if r.content and b'ERROR' not in r.content[:1000]:Path(f'archive/{k}.csv').write_bytes(r.content)
  return dict(key=k,url=url,sha=hashlib.sha256(r.content).hexdigest())
 except Exception as e:print(k,e,flush=True);return dict(key=k,url=url,error=str(e))
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5)as pool:out=list(pool.map(save,tasks))
 Path('visits.json').write_text(json.dumps(out,indent=1))
