"""Offline comparison of individual epoch unWISE W1/W2 centroids against Gaia DR3."""
import csv,math,numpy as np
from pathlib import Path
from collections import defaultdict
STAR='5628404318169472'
def dump(name,rr):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=rr[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rr)
def read(name):return list(csv.DictReader(open(name+'.csv')))
def yes(s):
 assert str(s).lower() in ['true','false','1','0','1.0','0.0'],s
 return float(str(s).lower() in ['true','1','1.0'])
def pm(a):return np.array([float(a['pmra']),float(a['pmdec'])])
def get(static=False):
 stars={r['source_id']:r for r in read('gaia')}
 phot=defaultdict(list)
 for r in read('unwise'):
  k=r['source'];s=stars[k]
  if not yes(r['primary']):continue
  if not (float(r['qf'])>.9 and float(r['fracflux'])>.9 and float(r['flux'])>0 and float(r['dflux'])>0 and float(r['flux'])>20*float(r['dflux'])):continue
  band=int(r['band'])
  t=(float(r['MJDMEAN'])-57388.5)/365.25
  x=(float(r['ra'])-float(s['ra']))*math.cos(math.radians(float(s['dec'])))*3.6e6
  y=(float(r['dec'])-float(s['dec']))*3.6e6
  f=float(r['flux'])
  if static:
   if math.hypot(x,y)>3000:continue
  elif np.linalg.norm([x,y]-t*pm(s))>2000:continue
  phot[k,band].append([t,x,y,yes(r['FORWARD']),22.5-2.5*math.log10(f),f])
 eligible=[]
 for k in stars:
  for b in (1,2):
   a=np.array(sorted(phot[k,b]))
   if len(a)<12 or min(a[:,0])>=-4 or max(a[:,0])<=3:break
   if b==2 and not 8.5<=np.median(a[:,4])<=13:break
  else:eligible.append(k)
 data={(k,b):np.array(sorted(phot[k,b])) for b in [1,2] for k in eligible}
 return stars,data,eligible
def fit(d):
 t,x,y,direction,mag,flux=d.T
 m=np.column_stack([np.ones(len(d)),direction,t])
 coeff=np.linalg.lstsq(m,d[:,1:3],rcond=None)[0]
 return coeff[-1],d[:,1:3]-m@coeff
def main():
 stars,data,eligible=get()
 print('eligible',len(eligible),'star',STAR in eligible,flush=True)
 assert STAR in eligible
 p=pm(stars[STAR]);speed=np.linalg.norm(p);u=p/speed;v=np.array([-u[1],u[0]])
 print(p,speed)
 tables=[];distances=[];centers=[];points=[]
 for mode in ['full','matched','late','forward','backward','static','same_tile']:
  sc,ds,el=get(static=True) if mode=='static' else (stars,data,eligible)
  if mode=='matched':
   el=[k for k in el if abs(np.median(ds[k,2][:,4])-np.median(ds[STAR,2][:,4]))<=1.]
  if mode=='same_tile':
   ts=defaultdict(set)
   for r in read('unwise'):
    if yes(r['primary']):ts[r['source']].add(r['coadd_id'])
   el=[k for k in el if ts[k]==ts[STAR]]
  for b in (1,2):
   def cut(a):
    if mode=='late':return a[a[:,0]>=-4]
    if mode=='forward':return a[a[:,3]==1]
    if mode=='backward':return a[a[:,3]==0]
    return a
   sub={k:cut(ds[k,b]) for k in el};sub={k:a for k,a in sub.items() if len(a)>=4 and np.ptp(a[:,0])>4}
   if STAR not in sub or len(sub)<5:continue
   controls=[k for k in sub if k!=STAR]
   raw={k:fit(a)[0] for k,a in sub.items()}
   delta={k:raw[k]-pm(sc[k]) for k in sub}
   corr={k:np.median([delta[j] for j in controls if j!=k],axis=0) for k in sub}
   errors={k:delta[k]-corr[k] for k in sub}
   e=errors[STAR];q=e+p
   trials=np.array([errors[k] for k in controls])
   alternate=e@u+.5*speed
   a=sub[STAR]
   tables.append(dict(mode=mode,band=b,epochs=len(a),years=np.ptp(a[:,0]),n_controls=len(trials),
     east_raw=raw[STAR][0],north_raw=raw[STAR][1],corr_east=corr[STAR][0],corr_north=corr[STAR][1],east=q[0],north=q[1],fraction=q@u/speed,angle_deg=np.degrees(np.arctan2(q@v,q@u)),
     along_error=e@u,cross_error=e@v,abs_error=np.linalg.norm(e),empirical68=np.quantile(np.linalg.norm(trials,axis=1),.68),empirical95=np.quantile(np.linalg.norm(trials,axis=1),.95),along95=np.quantile(abs(trials@u),.95),half_gap=alternate,half_equal_higher=sum((trials@u)>=alternate),as_bad=sum(np.linalg.norm(trials,axis=1)>=np.linalg.norm(e))))
   if mode=='full':
    for k,d in sub.items():
     distances.append(dict(source=k,band=b,epochs=len(d),mag=np.median(d[:,4]),pmra=pm(sc[k])[0],pmdec=pm(sc[k])[1],err_ra=errors[k][0],err_dec=errors[k][1],along=errors[k]@u))
    for row in a:
     tt,x,y,dr,mag,flux=row
     updates=[]
     for k in controls:
      d=sub[k];dd=d[(abs(d[:,0]-tt)<.15)&(d[:,3]==dr)]
      if len(dd)==1:updates.append(dd[0,1:3]-dd[0,0]*pm(sc[k]))
     fix=np.median(updates,axis=0)
     pos=np.array([x,y])-fix
     points.append(dict(band=b,year=tt+2016,forward=int(dr),mag=mag,nref=len(updates),east=x,north=y,bias_e=fix[0],bias_n=fix[1],along=pos@u,cross=pos@v,expected=tt*speed))
 dump('motion',tables);dump('controls',distances);dump('visits',points)
 return tables
if __name__=='__main__':main()
