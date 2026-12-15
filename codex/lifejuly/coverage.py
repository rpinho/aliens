from input import *
def candidates():
 p={r['label']:(float(r['lo']),float(r['hi']))for r in read('opportunities.csv')}
 p.update(dict(TESS=(0,0),W1=(1029.7,1031.5),W1a=(1029.65,1029.73),W1b=(1030.55,1030.64),W1c=(1031.50,1031.52),W2=(1034.5,1035.3),W2n=(1035.10,1035.12),W3=(1301,1303.6),W4=(1345.64,1345.656),W5=(1367.3,1368.3)))
 return p
def main():
 a,t,ok=patrol()
 coverage=[];obs=[]
 band=np.array([r['band']for r in a]);cam=np.array([r['camera']for r in a])
 for cat,(l,r)in candidates().items():
  for n in ([0] if cat=="TESS" else [-1,1,2]):
   ps=np.linspace(l,r,501);x=T+n*ps;center=T+n*(l+r)/2
   if x.max()<t.min()-.5 or x.min()>t.max()+.5:continue
   sep=t-center
   ind=np.where(abs(sep)<abs(n)*(r-l)/2+.4415)[0]
   enough=[]
   for j in ind:
    train=ok&(cam==cam[j])&(band==band[j])&(abs(sep)<=20)&(abs(sep)>abs(n)*(r-l)/2+1.5)
    ndates=len(np.unique(np.floor(t[train])))
    good=ok[j]and ndates>=3
    if good:enough.append(j)
    obs.append(dict(cat=cat,cycle=n,offset=sep[j],cam=cam[j],band=band[j],good=int(ok[j]),nbase=ndates))
   y=np.abs(t[enough][:,None]-x[None,:])
   coverage.append(dict(cat=cat,cycle=n,n=len(ind),quality=sum(ok[ind]),nbase=len(enough),cams=len(set(cam[enough])),dates=len(set(np.floor(t[enough]))),fraction=np.mean((y<.4375).any(0)),peak_samples=(y<.2575).sum(0).max(),max_samples=(y<.4375).sum(0).max(),nearest_hours=np.min(abs(sep))*24))
 write('coverage.csv',coverage);write('timing.csv',obs)
 print('dates',shift(np.array([target-.4515,target,target+.4515])))
if __name__=='__main__':main()
