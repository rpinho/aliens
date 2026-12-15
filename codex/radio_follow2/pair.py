import numpy as np
def corr(x,y):
 x=x-x.mean(-1,keepdims=True)
 y=y-y.mean(-1,keepdims=True)
 return (x*y).sum(-1)/np.maximum(np.sqrt((x*x).sum(-1)*(y*y).sum(-1)),1e-10)
def controls():
 rng=np.random.default_rng(77721)
 counts=np.zeros(3,int)
 for _ in range(64):
  f=lambda:rng.normal(size=(32,96,49))
  line=rng.uniform(2,5,(32,96,1))*np.exp(-np.arange(-24,25)**2/15)
  x=f()+line
  z=f()+line
  for i,y in enumerate((z,f(),rng.permuted(z,axis=2))):
   counts[i]+=np.sum(corr(x.reshape(32,-1),y.reshape(32,-1))>.35)
 print('pair checks',counts)
 assert counts[0]>=1946 and counts[1:].max()<=20
 return counts.tolist()
def match(a,K):
 x=np.clip(a,-5,5).reshape(96,-1)
 j=4096+K.reshape(96,1)+np.arange(-24,25)
 r=np.arange(96)[:,None]
 X=x[r,j]
 def pull(k):return x[r[None],j[None]+k[:,None,None]]
 def best(k):
  y=pull(k)
  cs=corr(X.ravel(),y.reshape(len(k),-1))
  w=cs.argmax()
  return int(k[w]),float(cs[w]),y[w]
 d,c,Y=best(np.arange(-3530,-3513))
 A=X.sum(1);B=Y.sum(1)
 def detrend(z):
  z=z.reshape(6,16);return (z-z.mean(1,keepdims=True)).ravel()
 # Compare 17-bin searches at spatial offsets. Overlap is expected, no p-value.
 rng=np.random.default_rng(79042)
 offs=rng.choice(np.r_[-3910:-3700,-3300:-300,301:3911],2048,replace=False)
 table=np.r_[-3918:3919]
 score=np.concatenate([corr(X.ravel(),pull(g).reshape(len(g),-1))for g in np.array_split(table,180)])
 greater=int((score[offs[:,None]+3918+np.arange(-8,9)].max(1)>=c).sum())
 out={'channelShift':d,'cellR':round(c,5),'timeR':round(float(corr(A,B)),5),'timeRwithin':round(float(corr(detrend(A),detrend(B))),5),'equalOrBetter':greater,'passes':c>.35 and greater<=20}
 print(out)
 return out
if __name__=='__main__':controls()
