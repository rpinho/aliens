from run import *
from scipy.stats import spearmanr
def run():
 assert np.isfinite(sky).all() and np.isfinite(motion).all() and np.isfinite(vec("bp_rp")[-1])
 assert len(set(f["sha256"]for f in frame))==len(frame)
 for b in ["K991217","K000921"]:assert ((band==b)&(ids[ga]==ID)).sum()==1
 gates=read('gates.csv')
 rng=np.random.default_rng(447184)
 out=[];checks=[]
 for b in sorted(set(g['b']for g in gates if g['use']=='1'and g['snr']=='40')):
  ix=select(b);i=ix[ids[ga[ix]]==ID]
  assert len(i)==1
  ok,c0,p0=measure(i)
  assert len(ok)==1
  I,c,p,y,ref=measure0(b)
  n=fi[I]==fi[i[0]]
  assert n.sum()>=5
  assert p[:,2].max()>p0[0,2] and p0[0,0]>40
  h=fits.Header.fromstring(images['headers'][fi[i[0]]].decode())
  w=WCS(h)
  ast=(w.all_pix2world(c0[0]+data[i,2:4],0)-sky[-1])*conv[-1]-time[i[0]]*motion[-1]
  assert np.max(abs(ast@rot-convert(c0,i)[0]))<.001
  for j,m in enumerate(('gauss','moment')):
   usable=[g for g in gates if g['b']==b and g['m']==m and g['snr']=='40'and g['use']=='1']
   if not usable:continue
   raw=convert(c0,i)[0,j];star=raw-np.median(y[n,j],axis=0);angle=star[0]/sep[i[0]]
   bootstrap=rng.choice(y[n,j,0],size=(32768,n.sum()))
   q=(raw[0]-np.median(bootstrap,axis=1))/sep[i[0]]
   out.append(dict(b=b,m=m,frame=fi[i[0]],sep=sep[i[0]],nref=n.sum(),snr=p0[0,0],peak=p0[0,2],sig=p0[0,6],u=star[0],cross=star[1],signed=angle,p05=np.quantile(q,.05),p95=np.quantile(q,.95),passfrac=np.mean(q>.12)))
   sel=p[:,0]>=40
   A=(y-ref)[sel,j,0]/sep[I[sel]];phase=np.linalg.norm(data[I[sel],4:6],axis=1)
   color=vec('bp_rp')[ga[I[sel]]];mag=vec('phot_g_mean_mag')[ga[I[sel]]];pm=np.linalg.norm(motion[ga[I[sel]]],axis=1)
   for label,v in [('color',color),('mag',mag),('pm',pm),('phase',phase),('snr',p[sel,0])]:
    checks.append(dict(b=b,m=m,key=label,corr=spearmanr(v,A,nan_policy='omit').statistic,lower=np.percentile(A,5),upper=np.percentile(A,95),greater=(A>=angle).sum(),n=len(A)))
 save('stellar',out);save('checks',checks)
if __name__=='__main__':run()
