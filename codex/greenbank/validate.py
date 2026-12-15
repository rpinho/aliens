import diagnostics as dg
import numpy as np
def run():
 sel=[7,9,11]
 first=np.load('powers.npz')['power'];hold=np.load('hold_powers.npz')['power'];h=dg.load('hold_headers')
 ix=np.r_[np.arange(-6300,-700,10),np.arange(710,6301,10)]
 ans=[];points=[]; normalized={}
 for j,i in enumerate(sel):
  assert set(h[j]['rows']).isdisjoint(dg.d[i]['rows']) and sorted(h[j]['rows']+dg.d[i]['rows'])==list(range(16))
  assert all(h[j][key]==dg.d[i][key] for key in ['mjd','mid','df','dt'])
 def get(phase,span):
  arrays=[]
  for j,i in enumerate(sel):
   n=np.array(dg.d[i]['rows']+h[j]['rows']);p=np.vstack([first[i],hold[j]])
   use={'initial':np.arange(6),'withheld':np.arange(6,16),'all':np.argsort(n)}[phase]
   dg.t=(n[use]-7.5)*h[j]['dt']
   if i not in normalized:normalized[i]=dg.normalize(p)
   zs=normalized[i][use]
   f,r=dg.prediction(i)
   a=dg.track(zs,f,r,span);arrays.append(a)
   if phase=='all' and span==1:
    for k,dt in enumerate(dg.t):
     pred=f+r*dt;ic=int(round((pred-dg.mid)/dg.df))+8000
     points.append(dict(scan=i,row=k,phase='withheld' if k in h[j]['rows'] else 'initial',pred=pred,nearest=dg.freq[ic],score=zs[k,ic-1:ic+2].sum()/np.sqrt(3)))
  for i,a in zip(sel+['joint'],arrays+[np.sum(arrays,axis=0)/np.sqrt(3)]):
   ans.append(dict(phase=phase,scan=i,width=span*2+1,score=a[6400],n_ge=sum(a[ix+6400]>=a[6400]),n=len(ix),max_ctrl=np.max(a[ix+6400])))
 for phase in ['initial','withheld','all']:
  for span in [1,0,2,4]:get(phase,span)
 dg.dump('validation',ans);dg.dump('by_row',points)
if __name__=='__main__':run()
