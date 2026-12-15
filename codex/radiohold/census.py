"""Exploratory coverage of the whole discretization, no selection or retraining."""
from stress import *
if __name__=='__main__':
 a=np.load('tracks.npy')[2:]
 z=m.standard(np.load(p/'window.npz')['y'].astype(float))
 x,y=[cross(z[ii],a[:,ii]) for ii in test]
 print('whole grid, off, late, both',len(x),x.sum(),y.sum(),(x&y).sum())
 assert tuple(v[::16].sum()for v in [x,y,x&y])==(678,12,2)
 print('16 disjoint systematic subsamples, off, late, both')
 print(np.array([[v[j::16].sum()for v in [x,y,x&y]]for j in range(16)]))
