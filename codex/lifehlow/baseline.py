from score import *
from catalog import load
def path(b):
 keys,F,O,C,H,T,D=load(b)
 flux=np.exp(O-O[7]-np.median(F-F[:,7,None],axis=0))
 curve=np.array([float(r[f'W{b}'])for r in epochs])
 curve=curve/curve[4]
 full=np.r_[flux[0],flux[2],curve]
 assert np.argmin(full)==1 and np.argmin(flux)==2
 return full,flux,C,H,T,D
def paths(b):
 full,flux,C,H,T,D=path(b)
 for k in (0,.05,.10,.20,.35,.50):
  yield f'S{int(100-100*k)}',1-full.min()*(1-k)/full
 if b==2:
  for f in (.983,.97,.95,.9313,.9131):
   v=full.copy();v[1]=f
   yield f'low{int(10000*f)}',1-f/v
  for f in (.983,.9313):
   v=full.copy();v[1]=f
   yield f'adverse{int(10000*f)}',1-.9*f/v
  for f in (.983,.9313):
   v=full.copy();v[1]=f
   yield f'brighter{int(10000*f)}',1-.8*f/v
def astrometry(b,obj=False):
 reduce(b,obj)
 data=months(b,obj)
 return data
if __name__=='__main__':
 b=2;data=astrometry(b)
 print(len(data),np.percentile([q[3]for q in data],[0,50,80,100]))
 print(Counter((0 in q[1],1 in q[1])for q in data))
 for tag1,f in paths(b):
  d=design(f,np.arange(len(t)));a=analyze(b,data,f)
  print(tag1,d['R'],d['C'],1/np.linalg.norm(d['w']),[(len(S),np.mean(np.array(S)>.5),np.mean(np.array(S)>-.5))for S in [[r['eta']for r in a if r['snr']>=snr and r['m']==m]for snr in (30,60)for m in methods]])
