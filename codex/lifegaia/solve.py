import numpy as np
P=[1302.3,1030.6,1034.9,1345.648,1367.8]
def orbit(t,s,c,p,e=0,omega=0):
 # edge-on conjunction occurs when true anomaly + omega = pi/2
 if not e: return np.column_stack([s,c])*np.sin(2*np.pi*t/p)[:,None]
 a=np.pi/2-omega;E0=2*np.arctan2(np.sqrt(1-e)*np.sin(a/2),np.sqrt(1+e)*np.cos(a/2))
 M=E0-e*np.sin(E0)+2*np.pi*t/p;E=M.copy()
 for i in range(8):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
 assert abs(E-e*np.sin(E)-M).max()<1e-10
 return np.column_stack([s,c])*((e-np.cos(E))*np.cos(omega)+np.sqrt(1-e*e)*np.sin(E)*np.sin(omega))[:,None]
def design(t,s,c,f):
 return np.column_stack([s,c,s*t/365.25,c*t/365.25,f])
def solve(X,A,sig,y):
 B=X/sig[:,None];Q=np.linalg.qr(B,mode='reduced')[0]
 T=A/sig[:,None];Z=T-Q@(Q.T@T)
 U,R=np.linalg.qr(Z,mode='reduced')
 inv=np.linalg.solve(R,U.T/sig)
 coef=inv@y
 alt=np.linalg.lstsq(np.column_stack([B,T]),y/sig,rcond=None)[0]
 assert np.max(abs(alt[-2:]-coef))<1e-7
 return coef,inv,U.T/sig
def calibrate(t,s,c,X,sig,y,seed,prt=True):
 rng=np.random.default_rng(seed)
 mats=[orbit(t,s,c,p) for p in P]
 res=[solve(X,z,sig,y)for z in mats]
 co,inv,W=res[0]
 test=np.array([r[2]for r in res])
 def score(Y):return ((test.reshape(-1,len(t))@Y).reshape(len(P),2,-1)**2).sum(axis=1)
 ang=rng.uniform(0,2*np.pi,8192)
 signal=.0504*mats[0]@np.array([np.sin(ang),np.cos(ang)])
 assert np.max(abs(np.linalg.norm(inv@signal,axis=0)-.0504))<1e-7
 ctrl=sig[:,None]*rng.standard_normal((len(t),8192))
 null=score(ctrl)
 alt=score(signal+ctrl)
 limit=np.quantile(null[:,:4096].max(axis=0),.99,method='higher')
 observed=score(y).ravel()
 if prt:
  print('fit amplitude uas, component standard errors',round(np.linalg.norm(co)*1000,3),np.round(1000*np.sqrt(np.diag((inv*sig)@(inv*sig).T)),3))
  print('five nominal delta chi2',np.round(observed,3),'global threshold',round(limit,3))
  print('holdout global false alarms, correct-window detections per 4096',int(sum(null[:,4096:].max(axis=0)>limit)),int(sum(alt[0,4096:]>limit)))
  print('recovery vs eccentric injections',end=' ')
  for w in [0,np.pi/2,np.pi,1.5*np.pi]:
   z=.0504*orbit(t,s,c,P[0],.15,w)@np.array([np.sin(ang),np.cos(ang)])
   print(int(sum(score(ctrl+z)[0,4096:]>limit)),end=' ')
  print()
 return observed,co
if __name__=='__main__':
 rng=np.random.default_rng(34);t=rng.uniform(-1700,100,91);a=rng.uniform(0,6.28,len(t))
 s,c=np.sin(a),np.cos(a);f=rng.normal(size=len(t))
 X=design(t,s,c,f)
 sig=rng.uniform(.02,.08,len(t))
 truth=X@rng.normal(size=5)
 u=orbit(t,s,c,P[0])
 assert np.allclose(orbit(t,s,c,P[0],1e-10),u,atol=5e-10,rtol=0)
 _,v=calibrate(t,s,c,X,sig,truth+u@np.array([.04,.03]),912)
 assert np.allclose(v,[.04,.03])
 print('synthetic validation only')
