from method import *
import json, csv
from pathlib import Path
# Explicit sparse track gathering independent from sliced peak scoring.
def direct(z):
 bins=np.arange(-768,768)
 d=((np.arange(16)-7.5)*17.986224128)
 idx=24576+bins[None,:]+np.rint(np.arange(-30,31)[:,None,None]*.01*d[None,:,None]/(-2.835503418452676)).astype(int)
 raw=z[:,np.arange(16)[None,:,None],idx]
 sums=raw.sum(axis=2)*.25
 k=sums.reshape(3,-1).argmax(1)
 return k%1536-768,k//1536*.01-.30,sums.reshape(3,-1).max(1)
def run():
 a=list(csv.DictReader(open('peaks.csv')))
 z=standard(np.load('window.npz')['y'][::2].astype(float))
 b,r,s=direct(z)
 grid=1926269531.25-181196800*2.835503418452676
 for j in range(3):
  assert abs(s[j]-float(a[j]['score']))<.000051
  assert abs(grid+b[j]*df-float(a[j]['hz']))<.00001
  assert abs(r[j]-float(a[j]['drift']))<.00001
 print('independent direct sum',s)
if __name__=='__main__':run()
