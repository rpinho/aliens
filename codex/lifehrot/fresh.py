from design import *
def forecast():
 t,y,k=ground('ASASg')
 idx=years(t)==2026;t=t[idx];k=k[idx];y=y[idx]
 x=design(t)[:,0,:]
 W=1/np.sqrt(np.unique(t.astype(int),return_inverse=True,return_counts=True)[2][np.unique(t.astype(int),return_inverse=True)[1]])
 def fit(t,x,k,y,W):
  coeff=np.linalg.lstsq(np.c_[groups(k),x]*W[:,None],y*W,rcond=None)[0][-2:]
  return np.arctan2(coeff[1],coeff[0])/(2*np.pi),np.linalg.norm(coeff)
 ang,b=fit(t,x,k,y,W)
 assert abs(delta(ang-phase)+.274388739)<1.e-6
 start=2461388.5
 assert start>t.max()
 def time(u):return str(Time(u,format='jd',scale='tcb').tdb.iso)
 rows=[]
 for j in range(10):
  base=T0+P*(np.ceil((start-T0)/P-ang)+ang+j)
  for label,z in [('faint',base),('bright',base-P/2)]:
   if z>=start:
    rows.append(dict(model='posthoc2026',epoch=label,tcbjd=f'{z:.6f}',tdb=time(z),begin=time(z-.1*P),end=time(z+.1*P),offset_mag=b if label=='faint' else -b))
 seq=sorted(rows,key=lambda r:r['tcbjd'])[:8]
 assert len(seq)==8 and abs(np.diff([float(r['tcbjd'])for r in seq])-P/2).max()<1.e-5
 assert all(a['epoch']!=b['epoch']for a,b in zip(seq,seq[1:]))
 save('forecast',seq)
if __name__=='__main__':forecast()
