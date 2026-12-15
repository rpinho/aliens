from pathlib import Path
import csv,numpy as np
from scipy.optimize import brentq
G=6.67430e-11
b=.76;k=.111;epoch=1730.164
t,rv,sigma=np.loadtxt('B1.csv',delimiter=',',skiprows=1).T
assert len(t)==43
nights=[]
for day in sorted(set(np.floor(t))):
 i=np.floor(t)==day;w=1/sigma[i]**2
 nights.append((np.average(t[i],weights=w),np.average(rv[i],weights=w),1/np.sqrt(w.sum())))
t,y,s=np.array(nights).T
assert len(t)==29
ps={z['label']:float(z['P']) for z in csv.DictReader(open('opportunities.csv'))if z['label'].startswith('G')}
ps.update(W1=1030.6,W2=1034.9,W3=1302.3,W4=1345.648,W5=1367.8)
assert len(ps)==18
def pos(p,e,w,dt):
 f0=np.pi/2-w
 E0=2*np.arctan2(np.sqrt(1-e)*np.sin(f0/2),np.sqrt(1+e)*np.cos(f0/2))
 M=E0-e*np.sin(E0)+dt*2*np.pi/p
 E=M.copy()
 for _ in range(10):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
 assert np.max(abs(E-e*np.sin(E)-M))<1e-11
 return 2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
def duration(p,e,w):
 # Leading order in Rstar/a, solve for the density from the chord speed.
 a=p/(np.pi*(21/24))*np.sqrt((1+k)**2-b*b)*np.sqrt(1-e*e)/(1+e*np.sin(w))
 rho=3*np.pi*a**3/(G*(p*86400)**2)
 return a,rho
def verify(p,e,w):
 a,rho=duration(p,e,w)
 ci=b*(1+e*np.sin(w))/((1-e*e)*a)
 def edge(d):
  f=pos(p,e,w,np.array([d]))[0]
  return a*(1-e**2)/(1+e*np.cos(f))*np.hypot(np.cos(f+w),ci*np.sin(f+w))-(1+k)
 tm=brentq(edge,-1,0);tp=brentq(edge,0,1)
 assert abs(edge(0)-(b-1-k))<1e-10
 assert abs(24*(tp-tm)-21)<.001
 return 24*(tp-tm)
def project(v,weights):
 return (v-np.sum(v*weights,axis=-1,keepdims=True)/weights.sum())*np.sqrt(weights)
def scores(z,u):
 c=z@u.T
 q=np.sum(u*u,axis=1)
 amp=np.clip(c/q,0,500)
 return amp*(2*c-amp*q),amp
def run():
 e,w=np.meshgrid(np.arange(31)*.01,np.deg2rad(np.arange(0,360,5)));e=e.reshape(-1,1);w=w.reshape(-1,1)
 print('profiles',len(e),'epochs',len(t))
 for jitter in [150,212,300]:
  W=1/(s*s+jitter**2)
  z=project(y,W)
  for name,p in ps.items():
   f=pos(p,e,w,t-epoch)
   X=np.cos(f+w)+e*np.cos(w)
   assert np.allclose(X[e.ravel()==0],-np.sin((t-epoch)*2*np.pi/p))
   gain,K=scores(z,project(X,W))
   a,rho=duration(p,e,w)
   val=gain-((rho.ravel()-409)/148)**2
   j=np.argmax(val);ecc=e[j,0];arg=w[j,0];dur=verify(p,ecc,arg)
   print(name,jitter,'RV gain circular',round(gain[0],3),'penalized best',round(val[j],3),'e',round(ecc,3),'w',round(np.rad2deg(arg),1),'K',round(K[j],2),'rho',round(rho[j,0],1),'duration h',round(dur,6))
 W=1/(s*s+212**2)
 ph=-np.sin(2*np.pi*(t-epoch)/np.array(list(ps.values()))[:,None])
 u=project(ph,W);j=list(ps).index('G03')
 gain,K=scores(project(y,W),u)
 rng=np.random.default_rng(212427)
 n=8192
 shuffled=project(rng.permuted(np.tile(y,(n,1)),axis=1),W)
 null=project(rng.normal(size=(n,len(y)))/np.sqrt(W),W)
 inject=null+162*u[j]
 sh=scores(shuffled,u)[0];g=scores(null,u)[0];v=scores(inject,u)[0]
 th=np.quantile(g.max(axis=1),.99)
 print('G03 circular gain',round(gain[j],4),'K',round(K[j],4),'out of',n,'local scramble',sum(sh[:,j]>=gain[j]),'global scramble',sum(sh.max(axis=1)>=gain[j]),'global Gaussian',sum(g.max(axis=1)>=gain[j]),'threshold',round(th,3),'injection any',sum(v.max(axis=1)>th),'correct period and significant',sum((v[:,j]>th)&(v.argmax(axis=1)==j)))
 assert np.allclose(scores(162*u,u)[1].diagonal(),162)
 assert (scores(-162*u,u)[1].diagonal()==0).all()
 # Negative control for detecting a constant velocity offset
 assert np.max(abs(scores(project(y+4100,W),u)[0]-gain))<1e-9
run()
