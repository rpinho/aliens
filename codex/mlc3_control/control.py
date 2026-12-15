from pathlib import Path
import numpy as np, json,hashlib,struct,pickletools,itertools
dt=17.986224128;df=-2.835503418452676
first=202658304
base=1926269531.25+first*df
def extract():
 a=Path('../../mlc8/top_8_data.pkl').read_bytes()
 assert len(a)==12613542 and hashlib.sha256(a).hexdigest()=='7ac4c68c552f6806bdf6bea52d0512190dc79780abefb383b817829ae131fe72'
 ops=[(k.name,v,p)for k,v,p in pickletools.genops(a) if 3154174<=p<4730735]
 assert ops[0][1]=='mlc3'
 y=[v for k,v,p in ops if k=='BYTEARRAY8']
 assert len(y)==1 and len(y[0])==1572864
 z=np.frombuffer(y[0],'<f4').reshape(6,16,4096)
 f=[v for k,v,p in ops if k=='BINFLOAT'][:2]
 assert np.allclose((np.array(f)*1e6-1926269531.25)/df,[first+4096,first],rtol=0,atol=.0001)
 def header(name):
  return [struct.unpack('<d',ops[j+4][1])[0]for j,(k,v,p) in enumerate(ops)if v==name]
 t=(np.array(header('tstart'))-57543)*86400
 assert np.allclose(header('foff'),df*1e-6,atol=1e-12)and np.allclose(header('tsamp'),dt)
 assert np.allclose(t,[8647,9023,9397,9782,10165,10527],atol=1e-3)
 np.savez_compressed('cutout.npz',y=z,t=t.round().astype(int))
def standard(y):
 med=np.median(y,axis=-1,keepdims=True)
 return (y-med)/(1.4826022185*np.median(abs(y-med),axis=-1,keepdims=True))
def score(y,k,width=3,clip=False,shifts=np.arange(32,1025,4)):
 d=np.r_[0,shifts,-shifts]
 n=y.shape[-1]
 idx=k[...,None]+d
 w=width//2
 assert idx.min()>=w and idx.max()<n-w
 v=sum(np.take_along_axis(y,idx+j,axis=-1)for j in range(-w,w+1))
 if clip:v=np.clip(v,-4,4)
 vals=v.sum(axis=-2)
 def strength(a):
  mid=np.median(a[...,1:],axis=-1)
  return (a[...,0]-mid)/(1.4826022185*np.median(abs(a[...,1:]-mid[...,None]),axis=-1))
 s=strength(vals)
 z=vals.sum(axis=-2);g=strength(z)
 exceed=(z[...,1:]>=z[...,0,None]).sum(-1)
 ok=(g>4)&(exceed<=.005*(len(d)-1))&((s>0).sum(-1)>=2)
 return g,exceed,s,ok
def controls():
 rng=np.random.default_rng(3472)
 out=np.zeros(4,dtype=int)
 for _ in range(64):
  n=32
  y=rng.standard_normal((n,3,16,256))
  b=rng.integers(-8,9,(n,1,1))+128
  d=rng.uniform(.6,1.2,(n,1,1))
  k=np.rint(b+d*(np.arange(48).reshape(1,3,16)-24)).astype(int)
  z=y.copy()
  for j in [-1,0,1]:np.put_along_axis(z,(k+j)[...,None],3.,axis=-1)
  for m,(a,c) in enumerate([(z,k),(z,k+28),(y,k),(z,k[:,::-1,::-1]+20)]):
   out[m]+=sum(score(a,c,shifts=np.arange(4,52,4))[3])
 print('2048 planted, shifted, noise, reversed and shifted',out)
 assert out[0]>=1946 and max(out[1:])<21
def compare():
 b=Path('prior.json').read_bytes()
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='7ee9b5b7d74406778d1acb4cbc18119ee5996744'
 r=json.loads(b)['cadences'][0]
 peaks=sorted(r['T4'],key=lambda q:q['scan'])
 assert [int(q['scan'].split('.gpuspec')[0][-4:])for q in peaks]==[*range(27,33),*range(39,45)]
 t=np.array([int(q['scan'].split('_57543_')[1][:5])for q in peaks])-8647
 assert max(abs(abs(t)-np.array([q['dt_s']for q in peaks])))<.001
 f=1e6*np.array([q['f_found']for q in peaks])-1351623638.
 v=np.load('cutout.npz');y=v['y'].astype(float)
 assert y.shape==(6,16,4096)and np.isfinite(y).all() and y.min()>0
 ti=v['t']-8647
 on=1e6*np.array([a['track_f_wide']for a in r['T1a']['per_on']])-1351623638.
 x=t[:6];y0=f[:6]
 m=np.median([(z2-z1)/(t2-t1)for (t1,z1),(t2,z2)in itertools.combinations(zip(x,y0),2)])
 fits={'early':np.polyfit(x,y0,1),'robust':[m,np.median(y0-m*x)],'target':np.polyfit(ti[::2],on,1)}
 z=standard(y);out={}
 for model,(rate,intercept)in fits.items():
  l=rate*t[6:]+intercept
  err=f[6:]-l
  perm=np.array(list(itertools.permutations(f[6:])))
  distance=np.sum(abs(perm-l),axis=1)
  projected=rate*(ti[:,None]+(np.arange(16)-7.5)*dt)+intercept
  k=np.rint((projected+1351623638.-base)/df).astype(int)
  info=dict(rate=float(rate),offset=float(intercept),late_hz=err.tolist(),late_matches=[int(sum(abs(err)<=abs(df)*i))for i in (1,2,5)],perm=int(sum(distance<=distance[0])),mad=float(np.median(abs(err))),relative=float(rate/1351623638.*1e9))
  for sign in [0,1]:
   for width in [3,1,5]:
    for clip in [False,True]:
     g,a,s,b=score(z[sign::2],k[sign::2],width,clip)
     info[f"{['ON','OFF'][sign]}_{width}_{int(clip)}"]=[float(g),int(a),s.tolist(),bool(b)]
  print(model,rate,info['late_matches'],err,info['perm'],info['ON_3_0'],info['OFF_3_0'])
  out[model]=info
 Path('scores.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
 import sys
 controls()
 if 'extract' in sys.argv:extract()
 compare()
