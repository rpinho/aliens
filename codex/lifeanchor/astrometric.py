from common import *
from coarse import coarse
def solve(h,a,coord,fold=0):
 # local gnomonic sky projection to approximate detector coordinates
 ra,dec=np.deg2rad(coord).T
 r0,d0=np.deg2rad([h['CRVAL1'],h['CRVAL2']])
 w=np.sin(dec)*np.sin(d0)+np.cos(dec)*np.cos(d0)*np.cos(ra-r0)
 xy=np.column_stack([np.cos(dec)*np.sin(ra-r0),np.cos(d0)*np.sin(dec)-np.sin(d0)*np.cos(dec)*np.cos(ra-r0)])
 G=np.rad2deg(xy/w[:,None])*3600
 obs=np.column_stack([a['x'],a['y']])
 q=obs-[h['CRPIX1'],h['CRPIX2']]
 H=np.array([[h[f'CD{i}_{j}']for j in [1,2]]for i in [1,2]])*3600
 O=q@H.T
 train=((sid.astype(np.int64)//128)%2==fold)
 train[0]=False
 valid=~train;valid[0]=False
 G=G@coarse(G,O,a,train)
 # cross-correlate offsets in arcseconds from the bright Gaia training subset.
 g=G[train&(mag<14.6)]
 diff=(O[None,:,:]-g[:,None,:]).reshape(-1,2)
 off=np.rint(diff/5).astype(int)+100
 ok=(off.min(1)>=0)&(off.max(1)<201)
 C=np.bincount(off[ok,0]*201+off[ok,1],minlength=201**2).reshape(201,201)
 center=(np.array(np.unravel_index(np.argmax(C),C.shape))-100)*5
 A=np.column_stack([np.ones(len(G)),G])
 tree=cKDTree(O)
 pred=G+center
 for rad in [15,8,4,2,1.5,1.5]:
  d,j=tree.query(pred)
  use=train&(d<rad)
  if sum(use)<4:break
  C=np.linalg.lstsq(A[use],O[j[use]],rcond=None)[0]
  pred=A@C
 d,j=tree.query(pred)
 use=train&(d<1.5);v=valid&(d<1.5)
 ctrl=cKDTree(O).query(pred+[19.,-33.])[0]
 stat=dict(nfit=int(use.sum()),fitmed=np.median(d[use]),ntest=int(v.sum()),testmed=np.median(d[v]),nshift=int(np.sum((ctrl<1.5)&valid)),dist=d[0])
 stat['accepted']=int(stat['nfit']>=35 and stat['ntest']>=15 and stat['fitmed']<.9)
 return stat,d,j
if __name__=='__main__':
 for j in [1,50,100,150]:
  i=list(csv.DictReader(open('selected.csv')))[j]['id']
  b=(Path('../data')/(i+'.range')).read_bytes()
  h=fits.Header.fromstring(b[2880:43200],sep='')
  a=fits.BinTableHDU.fromstring(b[43200:]).data
  print(i,solve(h,a,pos)[0],solve(h,a,pos,1)[0])
