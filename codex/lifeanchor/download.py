from probe import *
from times import *
def pick():
 g=groups(load())
 keep=lambda v:any(abs(q['mid']-T)<.60 for q in v)
 cameras=set(v[0]['camera']for v in g if keep(v))
 print('cameras',cameras)
 selected=[]
 for k,v in enumerate(g):
  if v[0]['camera']not in cameras:continue
  if not keep(v) and (len(v)<40 or v[-1]['mid']-v[0]['mid']<.5/24):continue
  n=min(len(v),48 if keep(v)else 24)
  for i in np.rint(np.linspace(0,len(v)-1,n)).astype(int):
   r=v[i]
   selected.append(dict(id=r['id'],visit=k,camera=r['camera'],event=int(keep(v)),mid=r['mid']))
 return sorted(selected,key=lambda r:(-r['event'],r['mid']))
if __name__=='__main__':
 a=pick();print('selected',len(a),flush=True)
 write('selected.csv',a)
 links={r['id']:r for r in json.load(open('../may.json'))}if Path('../may.json').exists()else {}
 with concurrent.futures.ThreadPoolExecutor(5)as pool:out=list(pool.map(fetch,[links.get(r['id'],r) for r in a]))
 if Path('manifest.json').exists():assert json.load(open('manifest.json'))==out
 else:Path('manifest.json').write_text(json.dumps(out,indent=1))
