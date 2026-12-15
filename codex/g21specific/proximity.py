from read import *
# Diagnostic only. Remove candidate samples the neighboring signal can influence.
for k,scans,on,P,t,rate,step,err in cases():
 if k!='G21-07':continue
 # The two models are frozen by the first analysis.
 a=np.rint((rate*t-err)/step).astype(int)
 b=np.rint((-.006*t-err)/step).astype(int)-10
 v=np.log(P);v-=np.median(v,axis=1)[:,None]
 v=np.clip(v/(1.4826*np.median(abs(v),axis=1)[:,None]),-6,6)
 idx=np.arange(-2,3)+a[:,None]
 y=v[np.arange(len(t))[:,None],idx+2048]
 with open('overlap.csv','w')as f:
  w=csv.writer(f);w.writerow('scan beam separation_min separation_max score available0 masked0 available1 masked1 available2 masked2 available3 masked3'.split())
  for j,r in enumerate(scans):
   sl=slice(16*j,16*j+16)
   z=y[sl];sep=abs(a[sl]-b[sl]);out=[j+1,r['target'][-3:],sep.min(),sep.max(),round(float(z.mean()),5)]
   for width in range(4):
    rem=z[abs(idx[sl]-b[sl,None])>width]
    out.extend([len(rem),round(float(rem.mean()),5)if len(rem)else ''])
   w.writerow(out)
