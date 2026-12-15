from compare import *
def measure_at(k,x,v,temp):
 band={'R':(5800,7550),'B':(3650,5800),'Z':(7550,9790)}
 b=next(b for b,(lo,hi) in band.items() if lo<=x<=hi)
 pre='9048'+b+'_';w=S[pre+'WAVELENGTH']
 if k=='all':
  f,iv,m,r=[S[pre+i] for i in ['FLUX','IVAR','MASK','RESOLUTION']]
 else:f,iv,m,r=[E[k+b+i] for i in ['FLUX','IVAR','MASK','R']]
 R0=dia_matrix((r.astype(float),np.arange(5,-6,-1)),shape=(len(w),len(w))).tocsr()
 ok=(abs(w-x)<18)&(iv>0)&(m==0)&np.isfinite(f)
 wt=np.sqrt(iv[ok])
 sel=abs(w-x)<24
 a=Pixels.__new__(Pixels);a.w=w[sel];a.A=R0[:,sel].toarray()/.8
 p=a.line(x,v)
 fraction=np.sum(p[ok]**2)/np.sum(p**2);core=sum(abs(w[ok]-x)<=1.6)
 Y=(f[ok]-int(temp)*(R0@S[pre+'TEMPLATE'])[ok])*wt
 A=np.column_stack([wt,(w[ok]-x)*wt,p[ok]*wt])
 cov=np.linalg.inv(A.T@A)
 y=(cov@A.T@Y)[2];s=np.sqrt(cov[2,2])
 return dict(center=x,flux=y,err=s,snr=y/s,power=fraction,core=core)
assignments=[('Ha',7847.445,6564.61,32.71,dict(OIII=5008.24,OIIIb=4960.30,Hb=4862.68,Hg=4341.68,NeIII=3869.86)),
 ('OII',7847.457,3727.092,36.65,dict(NeIII=3869.86,Hg=4341.68,Hd=4102.89))]
rows=[]
for ref,x,rest,v,group in assignments:
 for tag,l in group.items():
  for tmpl in [0,1]:
   for k in ['all']+keys:
    a=measure_at(k,x*l/rest,v,tmpl)
    rows.append(dict(model=ref,secondary=tag,template=tmpl,epoch=k,**a))
    if not tmpl and k=='all':print(ref,tag,*[round(float(a[j]),3) for j in a])
with open('secondary.csv','w') as file:
 w=csv.DictWriter(file,list(rows[0]));w.writeheader();w.writerows(rows)
