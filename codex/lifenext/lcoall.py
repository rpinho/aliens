from lcosearch import *
import concurrent.futures,hashlib
def summarize(d):
 return {k:i for k,i in d.items()if k in ['id','DATE_OBS','FILTER','SITEID','INSTRUME','PROPID','EXPTIME','OBJECT','RLEVEL','filename','public_date']}
def subset(pair):
 d1,d2=pair
 name=Path('../cache')/f'{d1}_{d2}.json'
 if not name.exists():
  data=query(str(d1),str(d2))
  name.write_text(json.dumps(data))
 else:data=json.loads(name.read_text())
 if len(data)>=50:
  mid=d1+(d2-d1)/2
  assert mid not in [d1,d2]
  return subset((d1,mid))+subset((mid,d2))
 return data
if __name__=='__main__':
 Path('../cache').mkdir(exist_ok=True)
 start=dt.date(2026,9,17)
 dates=[start+dt.timedelta(days=4*j)for j in range(18)]
 with concurrent.futures.ThreadPoolExecutor(3)as pool:allobs=list(pool.map(subset,zip(dates,dates[1:])))
 a={r['id']:r for d in allobs for r in d}
 out=sorted(a.values(),key=lambda x:x['DATE_OBS'])
 Path('lco.json').write_text(json.dumps([summarize(r)for r in out],indent=1))
 Path('../allobs.json').write_text(json.dumps(out))
