from donut import *
from coarse import coarse
def registration(a,fold=0):
 # star centroids in sky tangent coordinates from the header scale
 G=(pos-pos[0])*scale
 O=(a[:180,:2]-1199)*np.array([-.74,.74])
 train=(sid.astype(np.int64)//128)%2==fold
 train[0]=False
 Z=coarse(G,O,dict(flux=a[:180,2]),train)
 Y=G@Z
 g=Y[train&(mag<14)]
 d=(O[:80,None,:]-g[None,:,:]).reshape(-1,2)
 p=np.rint(d/12).astype(int)+150
 ix=(p.min(1)>=0)&(p.max(1)<301)
 C=np.bincount(p[ix,0]*301+p[ix,1],minlength=301**2).reshape((301,301))
 key=np.array(np.unravel_index(np.argmax(C),C.shape))
 shift=(key-150)*12
 print('fit',Z.round(3),shift,C.max(),end=' ')
 A=np.column_stack([np.ones(len(G)),G])
 tree=cKDTree(O);pred=Y+shift
 for rad in [15,10,6,4,3]:
  d,j=tree.query(pred);use=train&(d<rad)
  if use.sum()<4:break
  coef=np.linalg.lstsq(A[use],O[j[use]],rcond=None)[0]
  pred=A@coef
 print('counts',sum(d[train]<3),sum(d[~train]<3),'target',pred[0],d[0])
if __name__=='__main__':
 q=read(82174802)
 for rad in [60,70,80,90,100]:
  print(rad)
  a=corr(q,rad)
  for fold in [0,1]:registration(a,fold)
