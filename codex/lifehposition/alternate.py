from validate import *
from injection import project,check,fourier
def compare(b):
 rng=np.random.default_rng(8900)
 a=rng.normal(size=(53,11,11));u=np.ones(53)
 assert np.max(abs(a[:,:-1,1:]-fourier(a,-u,u)[:,1:,:-1]))<1e-10
 project(b,True,True)
 out=[]
 for method in methods:
  lim=next(float(q['rad_cut'])for q in read(f'thresholds{b}')if q['m']==method)
  for mode in ['trial','fourier']:
   R=read(f'{mode}indiv{b}')
   for key in sorted(set(r['test']for r in R)):
    if key.startswith('floor'):continue
    d=[q for q in R if q['m']==method and q['test']==key]
    diag=np.array([[float(q['disp_u']),float(q['disp_v']),float(q['delta'])]for q in d])
    trigger=np.sum(np.linalg.norm(diag[:,:2],axis=1)>lim)
    out.append(dict(b=b,m=method,kind=mode,test=key,n=len(d),hits=trigger,rad_cut=lim,median_change=np.median(diag[:,2]),along=np.median(diag[:,0]),cross=np.median(diag[:,1])))
 save(f'interp{b}',out)
if __name__=='__main__':compare(int(sys.argv[1]))
