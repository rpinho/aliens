from lcoall import *
def extra(st,en,site='elp'):
 args=dict(start=st,end=en,covers='POINT(301.564386 44.456886)',limit=50,reduction_level=91,observation_type='EXPOSE')
 if site:args['site_id']=site
 r=requests.get(base,params=args,timeout=75)
 print(r.status_code,st,en,len(r.content),flush=True);r.raise_for_status()
 data=r.json()['results']
 print(len(data),sorted(set((x['DATE_OBS'][:10],x['INSTRUME'])for x in data)),flush=True)
 return data
if __name__=='__main__':
 intervals=[('2019-08-29','2019-09-03',None),('2026-07-01','2026-08-01','elp'),('2026-08-01','2026-09-01','elp'),('2026-09-01','2026-09-18','elp'),('2026-11-22','2026-12-11','elp')]
 with concurrent.futures.ThreadPoolExecutor(3)as pool:a=list(pool.map(lambda it:extra(*it),intervals))
 raw=[r for c in a for r in c]
 Path('../extra.json').write_text(json.dumps(raw))
 Path('extras.json').write_text(json.dumps([summarize(r)for r in raw],indent=1))
