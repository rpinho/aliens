from pathlib import Path
import sys,csv,json,numpy as np,itertools
root=Path(sys.argv[1] if len(sys.argv)>1 else '../painter')
def read(f):return list(csv.DictReader((root/(f+'.csv')).open()))
def save(f,a):
 with open(f+'.csv','w') as fp:
  w=csv.DictWriter(fp,fieldnames=a[0].keys());w.writeheader();w.writerows(a)
scans=[38,40,42]
ch=json.loads((root/'headers.json').read_text())
h=[ch[str(i)] for i in scans]
df=abs(h[0]['step']); c=299792458.;freq=1814546010.
raw=np.load(root/'spectra.npz')
vel=np.array([[[float(r[x]) for x in ('vx','vy','vz')] for r in read('velocities') if int(r['scan'])==i] for i in scans])
t0=np.array([(v['ts']-h[0]['ts'])*86400 for v in h])
time=t0[:,None]+(np.arange(16)+.5)*h[0]['dt']
ang,dec=np.radians([h[0]['ra']*15,h[0]['decl']])
target=np.array([np.cos(ang)*np.cos(dec),np.sin(ang)*np.cos(dec),np.sin(dec)])
assert all(len(v['rows'])==16 and v['dt']==h[0]['dt'] and v['step']==-df for v in h)
def bend(T,F,V):
 u=(T[1]-T[0])/(T[2]-T[0]);wt=np.array([u-1,1.,-u])
 assert abs(wt.sum())<1e-12 and abs(wt@T)<1e-8
 b=wt@F;dv=wt@V*freq/c
 cap=np.linalg.norm(dv)
 need=max(0.,abs(b)-cap)/2
 # Construct a direction and linear law that attain the lower bound.
 if need>0:
  d=np.sign(b)*dv/cap
  adjusted=F-V@d*freq/c+np.sign(b)*need*np.array([1.,-1.,1.])
  assert abs(wt@adjusted)<1e-7 and abs(d@d-1)<1e-9
 return dict(bend_Hz=b,sky_max_Hz=cap,target_Hz=dv@target,required_error_Hz=need,channels=need/df,target_error_Hz=abs(b-dv@target)/2)
def centers(file,key):
 return np.array([float(next(r[key] for r in read(file) if int(r['scan'])==i)) for i in scans])
rows=[]
for f,k in [('fits','offset_Hz'),('robust','offset')]:
 d=bend(time.mean(axis=1),centers(f,k),vel.mean(axis=1))
 print(f,d)
 rows.append(dict(method=f,**d))
save('centers',rows)
peaks=[]
for i,s in enumerate(h):
 bins=np.arange(7000)
 f=s['first']+s['step']*(s['ch']+bins-3500)-freq
 focus=bins[abs(f)<=1600]
 ix=focus[np.argmax(raw[str(scans[i])][:,focus],axis=1)]
 peaks.append(f[ix])
P=np.array(peaks)
C=centers('robust','offset');D=centers('robust','slope')
good=abs(P-C[:,None]-D[:,None]*(time-time.mean(axis=1)[:,None]))<3*df
assert list(good.sum(axis=1))==[16,16,12]
rows=[]
for i in range(16):
 r=bend(time[:,i],P[:,i],vel[:,i])
 rows.append(dict(row=i,consistent=bool(good[:,i].all()),**r))
save('matched',rows)
for mask in (False,True):
 l=np.array([r['channels'] for r in rows if r['consistent'] or not mask])
 print(mask,len(l),l.min(),np.median(l),[int((l>i).sum()) for i in (1,2,3)])
# Lower bound for each set after dropping all but its most discrepant triple.
triples=[]
for tup in itertools.product(*[np.flatnonzero(row) for row in good]):
 sel=(np.arange(3),list(tup))
 triples.append(dict(a=tup[0],b=tup[1],c=tup[2],**bend(time[sel],P[sel],vel[sel])))
for n in (0,1,2,3,4):
 valid=sorted(triples,key=lambda r:-r['channels'])
 disjoint=[];used=set()
 for r in valid:
  ids={(x,r[x]) for x in 'abc'}
  if ids & used:continue
  disjoint.append(r);used.update(ids)
 print('even dropping',n,'lower bound',disjoint[n]['channels'])
save('disjoint',disjoint)
assert abs(rows[0]['channels']-3.10443)<.0001
assert sum(r['consistent'] for r in rows)==12
assert sum(r['consistent'] and r['channels']>3 for r in rows)==8
assert all(r['channels']>1 for r in rows)
assert all(len({r[k] for r in disjoint})==len(disjoint) for k in 'abc')
