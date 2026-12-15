from elp import *
def take(pair):
 st,en=pair
 name=Path('../cache')/(str(st).replace(' ','_')+'-'+str(en).replace(' ','_')+'.json')
 if not name.exists():name.write_text(json.dumps(extra(st.isoformat(),en.isoformat(),None)))
 d=json.loads(name.read_text())
 if len(d)>=50:
  mid=st+(en-st)/2
  assert en-st>dt.timedelta(minutes=5)
  return take((st,mid))+take((mid,en))
 return d
if __name__=='__main__':
 start=dt.datetime(2019,9,1)
 times=[start+dt.timedelta(hours=12*i)for i in range(13)]
 with concurrent.futures.ThreadPoolExecutor(3)as pool:a=list(pool.map(take,zip(times,times[1:])))
 raw={r['id']:r for sub in a for r in sub}
 Path('../historical.json').write_text(json.dumps(list(raw.values())))
 Path('historical.json').write_text(json.dumps([summarize(r) for r in raw.values()],indent=1))
