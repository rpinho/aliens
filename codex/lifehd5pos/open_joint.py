from frames import *
def measure(g,split):
 use=arr(g,'untouched')==1 if split=='unused'else np.ones(len(g),bool)
 q=np.digitize(arr(g,'mjd'),[61000,61200])+1
 n=use.sum()
 if n<(4 if split=='unused'else 10)or np.median(arr(g,'snr')[use])<15:return
 groups=[use&(q==j) for j in [1,2,3]if (use&(q==j)).sum()>=3]if split=='all'else[use]
 if split=='all'and len(groups)<2:return
 f=fractions(arr(g,'wave'));tau=speed*(arr(g,'mjd')-57388.5)/365.25
 value=np.column_stack([arr(g,'along')/f,tau,arr(g,'across')/f,f])
 return n,np.median(arr(g,'snr')[use]),np.median([np.median(value[ix],axis=0)for ix in groups],axis=0)
def revise(rows,label):
 if label=='primary':return rows
 F=defaultdict(list)
 for r in read('field_sky'):
  s=r['source'];a=st.G[s];b=st.G[ID]
  east=float(a['ra'])>=float(b['ra'])
  if (label=='east'and not east) or(label=='west'and east):continue
  if label=='color'and abs(float(a['bp_rp'])-float(b['bp_rp']))>.5:continue
  F[r['frame'],r['mode']].append([float(r['east']),float(r['north'])])
 out=[]
 for r in rows:
  z=F[r['frame'],r['mode']]
  if len(z)<10:continue
  v=np.array([float(r['east']),float(r['north'])])-np.median(z,axis=0)
  h=r.copy();h['along'],h['across']=v@rot;out.append(h)
 return out
def run():
 gates=[r for r in read('gate')if int(r['allow'])]
 assert gates and all(r['mw']!='none' and int(r['firm'])==0 for r in gates)
 if '--cut'in sys.argv:st.cut(Path('../../lifehrecur/raw'),True,True,[5])
 measured('object')
 W=wisetable();A,B,R=W[ID]
 obj=read('object_sky');results=[];stress=[];omission=[]
 for label in ['primary','east','west','color']:
  data=table(revise(obj,label))
  for gate in gates:
   m=gate['m'];split=gate['split'];mw=gate['mw'];j=int(mw=='moment')
   g=data[ID,m]
   tags=[-1]+([int(r['frame'])for r in g if split=='all'or int(r['untouched'])] if label=='primary'else [])
   for tag in tags:
    h=[r for r in g if int(r['frame'])!=tag]
    value=measure(h,split)
    if value is None: continue
    n,snr,(C,T,cross,F)=value
    L=(B[j,0]-C)/(T-R);S=.6*A[j,0]+.4*L
    rec=dict(m=m,mw=mw,split=split,label=label,drop=tag,n=n,snr=snr,F=F,T=T,wise=B[j,0]+R,D5=C+T,wise_cross=B[j,1],D5_cross=cross,L=L,eta=A[j,0],S=S)
    if tag>=0:omission.append(rec)
    elif label=='primary':results.append(rec)
    else:stress.append(rec)
 for z,name in [(results,'joint'),(stress,'subset'),(omission,'leave')]:save(name,z)
if __name__=='__main__':run()
