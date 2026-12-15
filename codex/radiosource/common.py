from pathlib import Path
import numpy as np,hashlib,sys
def sibling(name):
 for p in [Path('../'+name),Path('../../'+name+'/src'),Path('../../../outputs/alien-life')/name]:
  if p.is_dir():return p
 raise FileNotFoundError(name)
sys.path.insert(0,str(sibling('radioclock').resolve()))
from ridge import load,ridge,cuts,x,DF
dc=520704;mid=737705
low=dc-1033216//2; high=dc+1033216//2
assert low==4096 and high==1037312 and 70992297%1048576==mid
old=np.arange(1,19);new=np.r_[0,19:32]
def rawcenter():
 t,k,y=load()
 est=ridge(cuts(y,k,np.arange(32),np.zeros(32,int)),1.)
 centers=mid+k-8192+est[:,0]
 return y,centers,est[:,1],est[:,2]
def zscore(a):
 a=a.astype(float)
 a-=np.median(a,-1,keepdims=True)
 return a/(1.4826022185*np.median(abs(a),-1,keepdims=True))
