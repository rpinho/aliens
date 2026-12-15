from track import *
from concurrent.futures import ProcessPoolExecutor
def run(seed):
 rng=np.random.default_rng(seed)
 out=[]
 for j in range(128):
  t=np.repeat(np.arange(6)*310,16)+np.tile(np.arange(16)*18.25,6)
  on=np.repeat(np.arange(6)%2==0,16)
  prior=rng.uniform(-.15,.15);slope=prior+rng.uniform(-.04,.04)
  df=rng.choice([-2.794,2.794])
  peak=512+rng.integers(-100,101)+t*slope/df
  a=np.arange(1025)
  line=4*np.exp(-.5*((a-peak[:,None])/1.6)**2)
  noise=rng.standard_normal(line.shape)
  # Independent per-row cyclic shifts break coherence even for small drifts
  scrambled=line[np.arange(96)[:,None],(a+rng.integers(0,1025,(96,1)))%1025]
  out.append([test(np.exp(noise+sig),t,on,df,prior)[7] for sig in [line,0,scrambled,line*on[:,None]]])
 return np.array(out).sum(0)
if __name__=='__main__':
 with ProcessPoolExecutor(4)as pool:r=np.sum(list(pool.map(run,range(29300,29316))),axis=0)
 print('2048 per group',r)
 assert r[0]>=1946 and max(r[1:])<=20
