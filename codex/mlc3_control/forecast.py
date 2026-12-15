from control import *
T=np.array([6379,6729,7078,7425,7772,8116,8647,9397,10165,10898,11264,11629,12010,12389,12765],float)
Y=-np.array([101,85,68,51,35,19,-7,-46,-84],float)
def load():
 r=json.load(open('prior.json'))['cadences'][0]
 peaks=sorted(r['T4'],key=lambda q:q['scan'])
 f=np.array([q['f_found']for q in peaks[:6]]+[q['track_f_wide']for q in r['T1a']['per_on']]+[q['f_found']for q in peaks[6:]])
 x=(1926.26953125-f)*1e6/abs(df)
 assert max(abs(x-np.rint(x)))<1e-5
 d=np.array([q['drift_found']for q in peaks[6:]])
 return -np.rint(x)+202660977,d
def models():
 x,r=load()
 error=Y-2.5*x[:9];intercept=.5*(max(error)+min(error))
 mid=2.5*x[9:]+intercept
 slope=2.5*r/abs(df)
 out={'cross':(mid,slope)}
 for name,m in [('early',slice(0,6)),('on',slice(6,9))]:
  d,b=np.polyfit(T[m],Y[m],1)
  out[name]=(d*T[9:]+b,np.full(6,d))
 paths={}
 for name,(mid,rate)in out.items():
  idx=8192-np.rint(mid[:,None]+rate[:,None]*(np.arange(16)-7.5)*dt).astype(int)
  assert np.all((idx>6200)&(idx<10000))
  paths[name]=dict(mid=mid.tolist(),rate=(rate*abs(df)).tolist(),idx=idx.tolist())
 return paths
def run(cache):
 paths=models()
 data=[]
 for i in range(6):
  p=cache/str(72355+2*i);h=json.loads(p.with_suffix('.json').read_text())
  y=np.load(p.with_suffix('.npy'),allow_pickle=False)
  assert y.shape==(16,16384)and np.isfinite(y).all()and y.min()>0
  assert hashlib.sha256(y.tobytes()).hexdigest()==h['sha']
  assert h['id']==72355+2*i and abs((h['header']['tstart']-57543)*86400-T[9+i])<.001
  assert h['header']['foff']*1.e6==df and h['header']['tsamp']==dt and h['header']['fch1']==1926.26953125
  data.append(y)
 z=standard(np.array(data,dtype=float));results={}
 for name,ratio in paths.items():
  result={};idx=np.array(ratio['idx'])
  for group,subset in [('all',np.arange(6)),('consistent',np.array([1,2,4,5]))]:
   y=z[subset];k=idx[subset];n=len(subset)
   for w in [3,1,5]:
    for clip in [False,True]:
     g,a,s,b=score(y,k,w,clip,np.arange(32,6049,4))
     b=bool(g>4 and a<=.005*3010 and 3*sum(s>0)>=2*n)
     result[f'{group}_{w}_{int(clip)}']=dict(score=float(g),ties=int(a),scan=s.tolist(),gate=b)
   v=sum(y[np.arange(n)[:,None,None],np.arange(16)[None,None,:],k[None,:,:]+j]for j in [-1,0,1]).sum(-1)
   score0=v.diagonal().sum()
   pm=np.array(list(itertools.permutations(range(n))))
   sc=v[np.arange(n)[None,:],pm].sum(-1)
   result[group+'_perm']=int(sum(sc>=score0-1e-8))
  results[name]=result
 out=json.dumps(results,indent=2)+'\n'
 print(out)
if __name__=='__main__':
 import sys
 if len(sys.argv)>1:run(Path(sys.argv[1]))
 else:print(json.dumps(models(),indent=2))
