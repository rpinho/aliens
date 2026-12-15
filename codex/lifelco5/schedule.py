from common import *
def event_times():
 rows=[r for r in json.load(open('selected.json')) if r['DATE_OBS'][:10]in ['2023-06-01','2023-06-02']]
 # Metadata BJD from first observed site headers. Revalidated against all frame times on replay.
 out=[]
 coords={'sq39':(-156.2575333,20.7069694,3037.),'kb24':(-16.511725,28.300308,2390.)}
 for r in rows:
  c=r['INSTRUME'];x,y,h=coords[c]
  out.append(dict(id=r['id'],camera=c,band=r['FILTER'],date=r['DATE_OBS'].rstrip('Z'),exposure=r['EXPTIME'],lon=x,lat=y,height=h))
 astro(out)
 if Path('meta.csv').exists():
  full={int(r['id']):r for r in csv.DictReader(open('meta.csv'))}
  for r in out:
   if r['id']in full:assert abs(float(full[r['id']]['mid'])-r['mid'])<.1/86400
 return out
def template(rows,ps,duration=21,delta=0):
 x=np.array([r['mid'] for r in rows])-t0
 e=np.array([r['exposure'] for r in rows])/86400
 lag=x[:,None,None]+e[:,None,None]*np.linspace(-.5,.5,9)[None,None,:]-np.array(ps)[None,:,None]-delta
 return np.mean(model(lag,duration),axis=-1)
def report():
 rows=event_times()
 ps=np.linspace(1367.3,1368.3,10001)
 out=[];grid=[]
 for d in (18,21,24):
  for err in (-.004,0,.004):
   q=template(rows,ps,d,err)
   for c in CAM:
    for b in BAND+['both']:
     j=np.array([r['camera']==c and (b=='both'or b==r['band']) for r in rows])
     vals=q[j].mean(0)
     widths=q[j].max(0)
     out.append(dict(hours=d,error=err,camera=c,band=b,count=j.sum(),maxdepth=vals.max()*.011,at_min=vals[0]*.011,at_mid=vals[5000]*.011,at_max=vals[-1]*.011,maxP_any=np.max(ps[widths>0],initial=0.),maxP_half=np.max(ps[vals>.5],initial=0.),maxP_full=np.max(ps[np.min(q[j],axis=0)>1-1e-12],initial=0.),fraction_any=np.mean(widths>0)))
   if d==21 and err==0:
    write('timing.csv',[dict(**r,D_min=a,D_mid=b,D_max=c)for r,a,b,c in zip(rows,q[:,0],q[:,5000],q[:,-1])])
    print('nonzero overlap',np.sum(np.any(q>0,axis=1)))
    for k,p in enumerate(ps[::50]):
     v=dict(period=p)
     for cam in CAM:
      for band in BAND:
       mask=np.array([r['camera']==cam and r['band']==band for r in rows])
       v[cam+band]=np.mean(q[mask,50*k])
     grid.append(v)
 write('coverage.csv',out);write('grid.csv',grid)
if __name__=='__main__':report()
