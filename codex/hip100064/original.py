"""Use pre-existing ON anchors. All predictions are topocentric offsets from 1412483930 Hz."""
import csv,json,numpy as np
from pathlib import Path
from scipy.ndimage import median_filter
def dump(name,data):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
def load(name):return json.loads(Path(name+'.json').read_text())
F0=1412483930.
d=load('headers');arc=load('archive');ref=load('reference')
pmid=np.array([a['mjd']*86400+8*a['dt'] for a in d])
t=(np.array(d[0]['rows'])-7.5)*d[0]['dt']
df=d[0]['df'];mid=d[0]['mid']-F0;freq=mid+df*np.arange(-8000,8001)
assert all(a['df']==df and a['dt']==d[0]['dt'] and a['mid']==d[0]['mid'] for a in d)
def prediction(i):
 if i%2==0:
  f,r=ref[str(i)];return f-F0,r
 left=i-1 if i%6!=5 else i-3
 right=left+2
 f1=ref[str(left)][0]-F0;f2=ref[str(right)][0]-F0
 rate=(f2-f1)/(pmid[right]-pmid[left])
 return f1+rate*(pmid[i]-pmid[left]),rate
def normalize(x):
 x=x.astype(float)
 y=x-median_filter(x,size=(1,301),mode='nearest')
 return y/(np.median(abs(y),axis=1)[:,None]*1.4826)
def track(z,f,r,span=1):
 base=(z if span==0 else sum(np.roll(z,k,axis=1) for k in range(-span,span+1)))/np.sqrt(2*span+1)
 offs=np.arange(-6400,6401)
 center=np.rint((f+r*t-mid)/df).astype(int)+8000
 return base[np.arange(len(t))[:,None],center[:,None]+offs].sum(axis=0)/np.sqrt(len(t))
def summary(z,f,r):
 vals=track(z,f,r)
 off=np.r_[np.arange(-6300,-700,50),np.arange(750,6301,50)]
 fixed=vals[6400]
 local=np.array([track(z,f,rr) for rr in r+np.arange(-6,7)*.02])
 samples=local[:,6400+np.r_[0,off][:,None]+np.arange(-11,12)[None,:]].max(axis=(0,2))
 return dict(fixed=fixed,n_fixed_ge=sum(vals[6400+off]>=fixed),search=samples[0],n_search_ge=sum(samples[1:]>=samples[0]),controls=len(off),max_control=max(samples[1:]),pub_zero=track(z,0.,0.)[6400])
def run():
 x=np.load('powers.npz')['power'];a=[];rows=[];zs=[]
 for i in range(12):
  z=normalize(x[i]);zs.append(z)
  f,r=prediction(i);q=summary(z,f,r)
  ii=(abs(freq)<=512*abs(df))
  spos=[]
  for k,s in enumerate(t):
   window=(abs(freq-(f+r*s))<11.4)
   j=np.argmax(z[k,ii]);p=np.argmax(z[k,window]);spos.append(freq[window][p])
   rows.append(dict(scan=i,source=arc[i]['target'],row=d[i]['rows'][k],t=s,pred=f+r*s,full_peak=freq[ii][j],full_score=z[k,ii][j],near_peak=freq[window][p],near_score=z[k,window][p],peak_match=int(freq[window][p]==freq[ii][j])))
  rate,cn=np.polyfit(t,spos,1)
  a.append(dict(scan=i,role='ON' if i%2==0 else 'OFF',source=arc[i]['target'],f=f,slope=r,near_mid=cn,near_rate=rate,match=sum(t0['peak_match'] for t0 in rows[-6:]),**q))
 dump('scans',a);dump('rows',rows)
 agg=[]
 for case in [0,6]:
  for kind in [0,1]:
   ids=np.arange(case+kind,case+6,2)
   for span in [0,1,2,4]:
    arr=np.mean([track(zs[i],*prediction(i),span) for i in ids],axis=0)*np.sqrt(3)
    t0=arr[6400]
    idx=np.r_[np.arange(-6300,-700,10),np.arange(710,6301,10)]
    agg.append(dict(case=arc[case]['candidate'],role='ON' if kind==0 else 'OFF',width=1+2*span,score=t0,n_ge=sum(arr[idx+6400]>=t0),control_n=len(idx),high=np.max(arr[idx+6400]),best_local_offset=(np.argmax(arr[6389:6412])-11)*df,best_local=max(arr[6389:6412])))
 dump('stacked',agg)
if __name__=='__main__':run()
