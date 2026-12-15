from narrow import *
def grab(a,b):
 url=base.split('&start_date')[0]+f'&start_date={a}&end_date={b}'
 f=Path('../'+str(a)+'_'+str(b)+'.html')
 if a.month==b.month==10 and Path(f'../{a.day}_{b.day}.html').exists():f=Path(f'../{a.day}_{b.day}.html')
 if not f.exists():
  time.sleep(1)
  r=requests.get(url,timeout=30);r.raise_for_status();f.write_bytes(r.content)
 d=parse(f);more=bool(re.search('page=2',f.read_text()))
 print(a,b,len(d),more,flush=True)
 if more and (b-a).days>1:
  m=a+dt.timedelta(days=(b-a).days//2)
  return grab(a,m)+grab(m,b)
 if not d:assert 'KIC 8462852' in f.read_text()and ('No 'in f.read_text()or 'no 'in f.read_text())
 for row in d:assert str(a)<=row[4]<str(b)
 manifest.append([url,hashlib.sha256(f.read_bytes()).hexdigest(),len(d),int(more)])
 return d
manifest=[]
dates=[dt.date(2026,10,i)for i in [12,17,20,22,24,25,31]]+[dt.date(2026,11,6)]
dates+=[dt.date(2026,10,5),dt.date(2026,10,12)]
data=[]
for a,b in zip(dates,dates[1:]):
 if a>=b:continue
 data+=grab(a,b)
for k,z in [('archive',[['url','sha256','rows','partial']]+manifest),('photo',[['r','name','observer','jd','date','mag','err','band','type']]+sorted(data,key=lambda a:a[3]))]:
 with open(k+'.csv','w')as f:csv.writer(f,lineterminator='\n').writerows(z)
