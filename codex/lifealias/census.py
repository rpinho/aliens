from fetch import *
import datetime as dt
def get(a,b):
 url=base.split('&start_date')[0]+f'&start_date={a}&end_date={b}'
 f=Path('../'+str(a)+'_'+str(b)+'.html')
 if not f.exists():
  time.sleep(1)
  r=requests.get(url,timeout=30);r.raise_for_status();f.write_bytes(r.content)
 d=parse(f);more=bool(re.search('page=2',f.read_text()))
 print(a,b,len(d),more,sorted(set(r[2]for r in d)),flush=True)
 return d,more
if __name__=='__main__':
 for a,b in [(2,3),(3,4),(4,5),(5,6)]:get(dt.date(2019,9,a),dt.date(2019,9,b))
