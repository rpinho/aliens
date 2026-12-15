from lco import *
from gather import T,P,dp,bjd,Time
from input import write
def choose():
 rows=json.load(open('../private/aug.json'))
 jd=Time([r['DATE_OBS']for r in rows]).jd+np.array([r['EXPTIME']for r in rows])/172800
 x=bjd(jd)-T+P
 out=[]
 for cam in ['kb27','kb29']:
  for filt,exp in [('rp',120),('B',480)]:
   use=np.array([r['INSTRUME']==cam and r['FILTER']==filt and abs(r['EXPTIME']/exp-1)<=.05 for r in rows])
   ev=np.where(use&(abs(x)<.4415+dp))[0]
   bl=np.where(use&(abs(x)>1.5)&(abs(x)<=21))[0]
   day=np.floor(jd)
   days=sorted(set(day[bl]),key=lambda v:abs(v+0.5-T+P))
   use_days=[v for sign in [-1,1]for v in [k for k in days if (k+.5-T+P)*sign>0][:15]]
   selected=set(ev)
   for date in use_days:
    train=bl[day[bl]==date]
    for i in ev:
     diff=abs((jd[i]-jd[train])*1.00273790935)
     selected.add(train[np.argmin(abs(diff-np.rint(diff)))])
   print(cam,filt,len(ev),len(use_days),len(selected))
   for i in selected:
    r=rows[i]
    out.append(dict(id=r['id'],cam=cam,band=filt,site=r['SITEID'],date=r['DATE_OBS'],event=int(i in ev),day=int(day[i]),offset=x[i],exp=r['EXPTIME']))
 return sorted(out,key=lambda q:(-q['event'],abs(q['offset']),q['id']))
if __name__=='__main__':
 out=choose();write('selected.csv',out)
 rows={r['id']:r for r in json.load(open('../private/aug.json'))}
 with concurrent.futures.ThreadPoolExecutor(6)as pool:arr=list(pool.map(pull,[rows[r['id']]for r in out]))
 Path('files.json').write_text(json.dumps(arr,indent=1))
