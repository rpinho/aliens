import csv,requests,html,re,time,hashlib
from pathlib import Path
base='https://apps.aavso.org/v2/data/search/photometry/?target=KIC+8462852&start_date=2026-09-01&end_date=2026-12-01'
def parse(f):
 s=f.read_text()
 rows=[]
 for tr in re.findall(r'<tr\b[^>]*>(.*?)</tr>',s,re.S):
  d=[html.unescape(re.sub(r'<[^>]+>','',e)).strip() for e in re.findall(r'<td\b[^>]*>(.*?)</td>',tr,re.S)]
  if d and 'KIC 8462852' in d:assert len(d)==9;rows.append(d)
 return rows
if __name__=='__main__':
 allrows=[];hashes=[]
 for page in range(1,40):
  url=base if page==1 else base+'&page='+str(page)
  f=Path('../p'+str(page)+'.html')
  if not f.exists():
   time.sleep(.6);r=requests.get(url,timeout=40);r.raise_for_status();f.write_bytes(r.content)
  d=parse(f);print(page,len(d),d[0][0],d[-1][0],flush=True)
  assert d and all(a[1]=='KIC 8462852'for a in d)
  hashes.append([url,hashlib.sha256(f.read_bytes()).hexdigest()])
  allrows+=d
 assert all(float(a[3])>=float(b[3])for a,b in zip(allrows,allrows[1:]))
 for name,o in [('sources.csv',[['url','sha256']]+hashes),('measure.csv',[['r','name','observer','jd','date','mag','err','band','type']]+allrows)]:
  with open(name,'w')as f:csv.writer(f,lineterminator='\n').writerows(o)
