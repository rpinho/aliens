from fetch import *
import datetime as dt
def run(a,b,title):
 url=base.split('&start_date')[0]+'&start_date=2026-10-'+str(a)+'&end_date=2026-10-'+str(b)
 f=Path('../'+title+'.html')
 if not f.exists():
  r=requests.get(url,timeout=30);print(r.status_code,flush=True);r.raise_for_status();f.write_bytes(r.content)
 d=parse(f)
 print(title,len(d),[r[4]for r in d[::12]],'more',bool(re.search('page=2',f.read_text())),flush=True)
 return d
if __name__=='__main__':run(18,24,'nights')
