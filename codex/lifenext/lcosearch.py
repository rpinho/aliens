import requests,json,datetime as dt
from pathlib import Path
base='https://archive-api.lco.global/frames/'
def query(start,end):
 args=dict(start=start,end=end,covers='POINT(301.564386 44.456886)',limit=50,reduction_level=91,observation_type='EXPOSE')
 r=requests.get(base,params=args,timeout=70)
 print(r.status_code,len(r.content),r.url,flush=True);r.raise_for_status()
 data=r.json()['results']
 if data:print(len(data),data[0]['DATE_OBS'],data[-1]['DATE_OBS'],list(data[0].keys()),flush=True)
 return data
if __name__=='__main__':
 a=query('2026-10-17','2026-10-25')
 Path('../oct.json').write_text(json.dumps(a))
