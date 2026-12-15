from match import *
def robust(t,x):
 u=t[1::2].reshape(-1)
 y=x[:,1::2].reshape(len(x),-1)
 i,j=np.triu_indices(48,1)
 m=np.median((y[:,j]-y[:,i])/(u[j]-u[i]),1)
 b=np.median(y-u*m[:,None],1)
 e=x-b[:,None,None]-m[:,None,None]*t
 keep=(abs(m+.010)<.003)&(np.mean(abs(e[:,::2])<=abs(delta),axis=(1,2))>=.8)&(np.mean(abs(e[:,1::2])<=abs(delta),axis=(1,2))>=.8)
 return keep,m,b,e
# Regenerate independent data to avoid accidental overlap with imported data
rng=np.random.default_rng(9924)
a=rng.uniform(-.012,-.008,(4096,1,1))*tt+rng.uniform(-120,120,(4096,1,1))+rng.uniform(-1.4,1.4,(4096,6,16))
b=a.copy();b[:,::2]=b[rng.permutation(len(b)),::2]
z=rng.uniform(-250,250,a.shape);scr=rng.permutation(a.reshape(len(a),96).T).T.reshape(a.shape)
counts=[int(robust(tt,q)[0].sum()) for q in (a,b,z,scr)]
print('Control summary',counts)
assert counts==[4096,71,0,0]
assert max(counts[1:])>40
print('The stricter shuffled-pair rule failed. No robust fit to real scans.')
assert d['min_held']>.99 and d['min_diff']>.97 and d['scan_order']==list(range(6))
assert d['passed'] is False
