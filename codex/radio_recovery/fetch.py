import csv,requests,json,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def cases():
 return [x for x in csv.DictReader(open('score.csv')) if x['verdict']=='UNEXPLAINED' or x['telescope']=='Parkes' and x['n_cadences']=='3.0']
def download(target):
 path=Path('query')/(target+'.json')
 if not path.exists():
  try:
   r=requests.get('https://seti.berkeley.edu/opendata/api/query-files',params=dict(target=target,limit=2000),timeout=50)
   r.raise_for_status();d=r.json();path.write_text(json.dumps(d,indent=1))
  except Exception as ex: print(target,repr(ex));return
 d=json.loads(path.read_text())
 print(target,len(d['data']),sorted(set((r['target'],r['telescope']) for r in d['data']))[:10])
if __name__=='__main__':
 Path('query').mkdir(exist_ok=True)
 with ThreadPoolExecutor(4)as pool:list(pool.map(download,sorted({x['target']for x in cases()})))
