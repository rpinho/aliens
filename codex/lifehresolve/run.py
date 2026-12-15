from model import *
prefix='local'if LOCAL else ''
def measure0(b):
 ix=select(b);ind=ix[ids[ga[ix]]!=ID]
 idx,c,p=measure(ind);i=ind[idx]
 qc=np.array([np.sum(fi[i]==fi[j])>=6 for j in i])
 i,c,p=i[qc],c[qc],p[qc];y=convert(c,i)
 corr=np.array([np.median(y[(fi[i]==fi[j])&(i!=j)],axis=0)for j in i])
 return i,c,p,y,corr
def convert(c,i):
 return np.linalg.solve(J[i],(c-data[i,None,4:6]).swapaxes(-1,-2)).swapaxes(-1,-2)@rot
def trials(b):
 idx,c,p,y,ref=measure0(b)
 orig=im[idx].astype(float);S=sep[idx]
 snr,sky,amp,a,u,v,w,_=p.T
 if len(idx)<30:return [],[]
 z=orig-sky[:,None,None]
 rows=[];counts=[]
 for method,fn in [('cubic',shift),('fft',fourier)]:
  for mode,x0,y0 in [('nom',S,0*S),('opposite',-S,0*S),('transverse',0*S,S),('short',S-.2,0*S),('long',S+.2,0*S)]:
   offset=np.stack([x0,y0],axis=1)@rot.T
   uv=np.einsum('kij,kj->ki',J[idx],offset)
   ext=fn(z,*uv.T)
   for frac in [0,.05,.10,.15,.20,.25,.30,.40,.50]:
    mix=orig+frac*(ext-z)
    q,x,p1=coords(mix)
    record=np.full_like(c,np.nan)
    record[q]=convert(x,idx[q])-ref[q]
    sign=record[:,:,0]/S[:,None]
    if frac==0:assert np.nanmax(abs(record-y+ref))<1.e-7
    for k,m in enumerate(['gauss','moment']):
     for lim in (20,40,80):
      Y=sign[snr>=lim,k];n=len(Y)
      if not n:continue
      valid=np.isfinite(Y)
      hits=int(np.sum(Y>.12))
      counts.append(dict(b=b,method=method,mode=mode,m=m,lim=lim,frac=frac,n=n,hits=hits,rate=hits/n,loss=1-valid.mean(),med=np.nanmedian(Y)))
     if mode=='nom'and method=='cubic':
      for j,i in enumerate(idx):
       rows.append(dict(b=b,m=m,frac=frac,source=ids[ga[i]],frame=fi[i],snr=snr[j],peak=amp[j],sig=w[j],signed=sign[j,k],phase=np.linalg.norm(data[i,4:6])))
 return counts,rows
def run():
 check();tests=[];R=[]
 for b in sorted(set(band)):
  if not LOCAL and b in ('H','CH4'):continue
  a,r=trials(b);tests.extend(a);R.extend(r)
 save(prefix+'controls',R);save(prefix+'trial',tests)
 summary=[]
 for b in sorted(set(r['b']for r in tests)):
  for m in ('gauss','moment'):
   for lim in (20,40,80):
    sel=[r for r in tests if r['b']==b and r['m']==m and r['lim']==lim]
    n=sel[0]['n'];null=sel[0]['rate']
    for frac in sorted(set(r['frac']for r in sel)):
     both=[r for r in sel if r['frac']==frac]
     nominal=[r for r in both if r['mode']=='nom']
     neg=[r for r in both if r['mode']in ('opposite','transverse')]
     stress=[r for r in both if r['mode']in('short','long')]
     power=min(r['rate']for r in nominal);fp=max(r['rate']for r in neg);loss=max(r['loss']for r in neg)
     condition=n>=30 and max(null,fp,loss)<=.05
     summary.append(dict(b=b,m=m,snr=lim,n=n,frac=frac,null=null,nom=power,neg=fp,drop=loss,stress=min(r['rate']for r in stress),use=int(condition and power>=.85),strict=int(condition and power>=.95)))
 save(prefix+'gates',summary)
if __name__=='__main__':run()
