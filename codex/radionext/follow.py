from evaluate import *
z,t=read()
k=t['primary'].astype(int)+8192
def all_offsets(k):
 return sum(z[np.arange(12)[:,None,None],np.arange(16)[None,:,None],k[:,:,None]+np.arange(-6400,6401)+j]for j in [-1,0,1]).sum(1)
X=all_offsets(k)
ref=X[:,6400+m.shifts[1:]];med=np.median(ref,axis=1)
u=(X-med[:,None])/(1.4826022185*np.median(abs(ref-med[:,None]),axis=1)[:,None])
for w in (8,32,128):
 a=u[:,6400-w:6401+w]
 print(w,'nearest peaks',a.argmax(axis=1)-w,'powers',a.max(axis=1).round(2))
for width in [1,3,5]:
 for kt in ['primary','held']:
  q=m.ap(z,t[kt]*df,width)
  for sl in [slice(6,12),np.r_[6:10,11],slice(0,12)]:
   a,b,c,d,_=m.stats(q[sl]);print(kt,width,len(q[sl]),round(a,4),b,d)
h=json.loads(Path('headers.json').read_text())
cat=json.loads(Path('times.json').read_text())['data']
r=tracks(np.array([next(q['mjd']for q in cat if q['id']==i['id'])for i in h]))['primary']
for i in [0,6]:
 a,b,c,d,_=m.stats(m.ap(z,r*df)[i:i+6])
 print('catalog',i,round(a,4),b,d,'changed',np.count_nonzero(r[i:i+6]!=t['primary'][i:i+6]))
