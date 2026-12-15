from models import *
checks()
def read(k):
 rows=list(csv.DictReader(open(f'allsky_4band_{k}_psd.csv')))
 assert rows and 'ra'in rows[0]
 return rows
def mag(r):
 return np.array([float(r[f'w{k}mpro']) if r[f'w{k}mpro']else np.nan for k in range(1,5)])
a=read('p3as')
print(len(a),a[:1])
assert len(a)==1
a=a[0]
assert a['cc_flags']=='0000' and a['nb']=='1' and a['ext_flg']=='0' and set(a['ph_qual']).issubset(set('AB'))
star=np.arange(4000,5001,25);cool=np.arange(100,2201,2)
s=color(star)[:,None,:];c=color(cool)[None,:,:]
def assess(m):
 y=10**(-.4*(m[1:]-m[0]))
 err,i,j,f=best(s,c,y)
 print(m,err,star[i],cool[j],f)
 return err
val=assess(mag(a))
raw=read('p1bs')
m=np.stack([mag(r)for r in raw])
print('raw',len(raw),np.isfinite(m).sum(axis=0),min(float(r['mjd'])for r in raw),max(float(r['mjd'])for r in raw))
print('flags',set(r['cc_flags'] for r in raw))
if np.isfinite(m).all():assess(np.median(m,axis=0))
assert all('U' not in r['ph_qual']and len(r['ph_qual'])==4 and int(r['qual_frame'])>0 for r in raw)
t=np.array([float(r['mjd'])for r in raw])
keep=np.array([r['cc_flags']=='0000'for r in raw])
assert sum(keep)==18
for mask in [keep,t<55300,t>=55300,keep&(t<55300)]:
 print('subset',sum(mask))
 assess(np.median(m[mask],axis=0))
# Arbitrary normalization check by minimizing the range of magnitude residuals.
def unanchor(y):
 left,right=0,1
 f0=np.zeros((1,1,1))
 for _ in range(26):
  e=.5*(left+right)
  # alpha*stellar+beta*other has to lie between y/s and y*s.
  # Intersect constraints on common scale by requiring all pairwise ratios.
  z=np.r_[1,10**(-.4*(y[1:]-y[0]))]
  x=np.concatenate([np.ones((len(s),1,1)),s],axis=-1)/z
  d=np.concatenate([np.ones((1,c.shape[1],1)),c],axis=-1)/z-x
  lo=np.zeros(d.shape[:2]);hi=np.ones_like(lo)
  for i in range(4):
   for j in range(4):
    if i==j:continue
    q=10**(.8*e);b=d[:,:,i]-q*d[:,:,j];a=q*x[:,:,j]-x[:,:,i]
    assert not (b==0).any()
    lo=np.where(b<0,np.maximum(lo,a/b),lo)
    hi=np.where(b>0,np.minimum(hi,a/b),hi)
  if np.any(lo<=hi):right=e
  else:left=e
 return right
print('All-Sky magnitude residual with free normalization',unanchor(mag(a)))
assert .173<val<.175
assert len(raw)==19
cases=list(csv.DictReader(open('sensitivity.csv')))
assert len(cases)==9 and all(int(r['n01'])==0 and int(r['n02'])>0 for r in cases)
assert min(float(r['max_error'])for r in csv.DictReader(open('pairs.csv')))<.007
