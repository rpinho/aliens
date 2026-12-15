from light import *
from scipy.stats import spearmanr
from collections import defaultdict
def rho(x,y):
 return spearmanr(x,y).statistic if len(x)>=3 else np.nan
import sys
primary='--primary' in sys.argv
ztf=[r for r in read('ztf') if not primary or r['field']=='452'];wise=read('neowise')
def filtered(f):return np.array([(float(r['mjd']),float(r['mag'])) for r in ztf if int(r['catflags'])==0 and r['filtercode']=='z'+f])
pair=[];res=[];infra=[]
for band in 'gr':
 z=filtered(band)
 for b in (1,2):
  mode='PDC' if b==1 else 'SAP'
  for k in ids:
   groups=[]
   for s in sectors:
    t,f=binlc(k,s,b).T
    t+=56999.5
    data=defaultdict(list)
    for d,m in z:
     j=np.argmin(abs(t-d))
     if abs(t[j]-d)<=.15:data[int(d)].append([10**(-.4*m),f[j]])
    if len(data)<3:continue
    values=np.array([np.median(v,axis=0) for v in data.values()])
    values=100*(values/np.median(values,axis=0)-1)
    groups.append((s,values))
    if k==ids[0]:
     for day,(x,y) in zip(data,values):pair.append(dict(filter=band,mode=mode,sector=s,mjd=day,ztf_pct=x,tess_pct=y))
   for omit in ([None]+[s for s,v in groups] if k==ids[0] else [None]):
    if not [v for s,v in groups if s!=omit]:continue
    x,y=np.concatenate([v for s,v in groups if s!=omit]).T
    res.append(dict(filter=band,id=k,mode=mode,omit=str(omit),n=len(x),rho=rho(x,y)))
 for win in [10,30]:
  rows=[]
  for r in wise:
   d=float(r["mjd"])
   vals=defaultdict(list)
   for t,m in z:
    if abs(t-d)<=win:vals[int(t)].append(m)
   if len(vals)>=3:
    rows.append(dict(filter=band,days=win,mjd=d,n=len(vals),ztf_mag=np.median([np.median(u) for u in vals.values()]),w2_mJy=1000*float(r["W2"])))
  infra.extend(rows)
  print(band,win,len(rows),rho([-v['ztf_mag'] for v in rows],[v['w2_mJy'] for v in rows]))
if primary:dump("correlation452",res);dump("windows452",infra)
else:dump("paired",pair);dump("correlation",res);dump("windows",infra)
print("Closest TESS bin to an IR visit",min(abs(v+56999.5-float(r['mjd'])) for s in sectors for v in binlc(ids[0],s,1)[:,0] for r in wise))
