from census import *
log=[]
for a,b in [('2016-02-14','2016-02-18'),('2023-03-21','2023-03-25'),('2026-10-07','2026-10-09')]:
 rows,more=get(a,b);assert not more
 f=Path('../'+a+'_'+b+'.html')
 log.append([a,b,len(rows),hashlib.sha256(f.read_bytes()).hexdigest()])
 print([r[4] for r in rows])
with open('dates.csv','w')as f:csv.writer(f,lineterminator='\n').writerows([['a','b','n','sha256']]+log)
